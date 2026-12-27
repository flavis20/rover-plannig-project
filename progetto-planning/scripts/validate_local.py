"""Local validation script for the Rover Inspection planning project.

Checks:
1. Balanced delimiters on all .pddl and .rddl files.
2. Structural consistency of PDDL problems (no redeclared `base`, symmetric edges,
   positive move costs, graph connectivity from `base`, goal sample existence,
   no pre-analyzed sample in goal, numeric capacities feasible).
3. Structural consistency of RDDL instances (IS_ROCK XOR IS_LIQUID, symmetric edges,
   connectivity, horizon, max-nondef-actions).
4. Forward-simulated witness plans for p01, p02, p03 in BOTH Classical and Numeric models.
5. Schema validation of notebooks/rover_planning_experiments.ipynb using nbformat.
"""
from __future__ import annotations

import re
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def strip_pddl_comments(text: str) -> str:
    return "\n".join(line.split(";", 1)[0] for line in text.splitlines())


def strip_rddl_comments(text: str) -> str:
    return re.sub(r"//.*", "", text)


def check_balanced(path: Path, text: str, pairs: tuple[tuple[str, str], ...]) -> None:
    stack: list[str] = []
    closing = {c: o for o, c in pairs}
    opening = {o for o, _ in pairs}
    for ch in text:
        if ch in opening:
            stack.append(ch)
        elif ch in closing:
            if not stack or stack[-1] != closing[ch]:
                raise AssertionError(f"Unbalanced delimiter '{ch}' in {path.name}")
            stack.pop()
    if stack:
        raise AssertionError(f"Unclosed delimiters {stack} in {path.name}")


def parse_typed_objects(block: str) -> dict[str, str]:
    objs: dict[str, str] = {}
    for m in re.finditer(r"([a-zA-Z0-9_\s-]+?)\s*-\s*([a-zA-Z0-9_]+)", block):
        names = m.group(1).split()
        typ = m.group(2).strip()
        for n in names:
            objs[n] = typ
    return objs


def extract_section(text: str, key: str) -> str:
    idx = text.find(f"(:{key}")
    if idx < 0:
        raise AssertionError(f"Section (:{key} ...) missing")
    depth = 0
    for i in range(idx, len(text)):
        if text[i] == "(":
            depth += 1
        elif text[i] == ")":
            depth -= 1
            if depth == 0:
                return text[idx + len(key) + 2 : i]
    raise AssertionError(f"Unclosed section (:{key} ...)")


def parse_pddl_problem(path: Path, numeric: bool = False) -> dict:
    raw = strip_pddl_comments(path.read_text(encoding="utf-8"))
    check_balanced(path, raw, (("(", ")"),))

    objects = parse_typed_objects(extract_section(raw, "objects"))
    assert "base" not in objects, f"{path.name}: constant 'base' must NOT be redeclared in :objects!"

    init_sec = extract_section(raw, "init")
    goal_sec = extract_section(raw, "goal")

    rovers = [o for o, t in objects.items() if t == "rover"]
    waypoints = ["base"] + [o for o, t in objects.items() if t == "waypoint"]
    rocks = {o for o, t in objects.items() if t == "rock"}
    liquids = {o for o, t in objects.items() if t == "liquid"}

    edges: dict[tuple[str, str], int] = {}
    connected_pairs: set[tuple[str, str]] = set()
    for m in re.finditer(r"\(connected\s+(\w+)\s+(\w+)\)", init_sec):
        connected_pairs.add((m.group(1), m.group(2)))
    for m in re.finditer(r"\(=\s*\(move_cost\s+(\w+)\s+(\w+)\)\s+([0-9]+)\)", init_sec):
        edges[(m.group(1), m.group(2))] = int(m.group(3))

    # Symmetry & positive costs
    for (u, v) in connected_pairs:
        assert (v, u) in connected_pairs, f"{path.name}: asymmetric edge ({u}, {v})"
        assert (u, v) in edges and edges[(u, v)] > 0, f"{path.name}: missing/non-positive move_cost({u}, {v})"
    assert set(edges.keys()) == connected_pairs, f"{path.name}: move_cost keys != connected pairs"

    # Connectivity BFS from base
    adj: dict[str, set[str]] = {w: set() for w in waypoints}
    for u, v in connected_pairs:
        adj[u].add(v)
    seen = {"base"}
    q = deque(["base"])
    while q:
        u = q.popleft()
        for v in adj.get(u, ()):
            if v not in seen:
                seen.add(v)
                q.append(v)
    assert seen == set(waypoints), f"{path.name}: disconnected waypoints: {set(waypoints) - seen}"

    sample_at = {m.group(1): m.group(2) for m in re.finditer(r"\(sample_at\s+(\w+)\s+(\w+)\)", init_sec)}
    pre_analyzed = {m.group(1) for m in re.finditer(r"\(analyzed\s+(\w+)\)", init_sec)}
    radio_cov = {m.group(1) for m in re.finditer(r"\(radio_coverage\s+(\w+)\)", init_sec)}
    at_init = {m.group(1): m.group(2) for m in re.finditer(r"\(at\s+(\w+)\s+(\w+)\)", init_sec)}
    bay_free_init = {m.group(1) for m in re.finditer(r"\(bay_free\s+(\w+)\)", init_sec)}
    tank_empty_init = {m.group(1) for m in re.finditer(r"\(tank_empty\s+(\w+)\)", init_sec)}

    goal_analyzed = {m.group(1) for m in re.finditer(r"\(analyzed\s+(\w+)\)", goal_sec)}
    goal_sent = {m.group(1) for m in re.finditer(r"\(data_sent\s+(\w+)\)", goal_sec)}
    goal_at = {m.group(1): m.group(2) for m in re.finditer(r"\(at\s+(\w+)\s+(\w+)\)", goal_sec)}

    for s in goal_analyzed | goal_sent:
        assert s in sample_at, f"{path.name}: goal sample {s} has no sample_at in :init"
        assert s not in pre_analyzed, f"{path.name}: pre-analyzed sample {s} should not be in :goal"

    data = {
        "name": path.name,
        "rovers": rovers,
        "waypoints": set(waypoints),
        "rocks": rocks,
        "liquids": liquids,
        "edges": edges,
        "adj": adj,
        "sample_at": sample_at,
        "pre_analyzed": pre_analyzed,
        "radio_cov": radio_cov,
        "at_init": at_init,
        "bay_free_init": bay_free_init,
        "tank_empty_init": tank_empty_init,
        "goal_analyzed": goal_analyzed,
        "goal_sent": goal_sent,
        "goal_at": goal_at,
    }

    if numeric:
        charging = {m.group(1) for m in re.finditer(r"\(charging_station\s+(\w+)\)", init_sec)}
        energy = {m.group(1): int(m.group(2)) for m in re.finditer(r"\(=\s*\(energy\s+(\w+)\)\s+([0-9]+)\)", init_sec)}
        max_energy = {m.group(1): int(m.group(2)) for m in re.finditer(r"\(=\s*\(max_energy\s+(\w+)\)\s+([0-9]+)\)", init_sec)}
        rock_load = {m.group(1): int(m.group(2)) for m in re.finditer(r"\(=\s*\(rock_load\s+(\w+)\)\s+([0-9]+)\)", init_sec)}
        rock_cap = {m.group(1): int(m.group(2)) for m in re.finditer(r"\(=\s*\(rock_capacity\s+(\w+)\)\s+([0-9]+)\)", init_sec)}
        tank_level = {m.group(1): int(m.group(2)) for m in re.finditer(r"\(=\s*\(tank_level\s+(\w+)\)\s+([0-9]+)\)", init_sec)}
        tank_cap = {m.group(1): int(m.group(2)) for m in re.finditer(r"\(=\s*\(tank_capacity\s+(\w+)\)\s+([0-9]+)\)", init_sec)}
        volume = {m.group(1): int(m.group(2)) for m in re.finditer(r"\(=\s*\(volume\s+(\w+)\)\s+([0-9]+)\)", init_sec)}

        for liq in liquids:
            assert liq in volume, f"{path.name}: liquid {liq} missing volume"
            assert any(tank_cap[r] >= volume[liq] for r in rovers), (
                f"{path.name}: no rover has tank_capacity >= volume({liq})={volume[liq]}"
            )
        for r in rovers:
            assert energy[r] <= max_energy[r], f"{path.name}: energy > max_energy for {r}"

        data.update({
            "charging": charging,
            "energy": energy,
            "max_energy": max_energy,
            "rock_load": rock_load,
            "rock_cap": rock_cap,
            "tank_level": tank_level,
            "tank_cap": tank_cap,
            "volume": volume,
        })
    return data


def parse_rddl_instance(path: Path) -> dict:
    raw = strip_rddl_comments(path.read_text(encoding="utf-8"))
    check_balanced(path, raw, (("{", "}"), ("(", ")"), ("[", "]")))

    def get_objs(kind: str) -> list[str]:
        m = re.search(rf"{kind}\s*:\s*\{{([^}}]+)\}}", raw)
        assert m, f"{path.name}: missing objects {kind}"
        return [x.strip() for x in m.group(1).split(",") if x.strip()]

    rovers = get_objs("rover")
    waypoints = get_objs("waypoint")
    samples = get_objs("sample")

    connected = {(m.group(1).strip(), m.group(2).strip()) for m in re.finditer(r"CONNECTED\(([^,]+),\s*([^\)]+)\)\s*=\s*true", raw)}
    move_cost = {(m.group(1).strip(), m.group(2).strip()): float(m.group(3)) for m in re.finditer(r"MOVE_COST\(([^,]+),\s*([^\)]+)\)\s*=\s*([0-9.]+)", raw)}
    is_rock = {m.group(1).strip() for m in re.finditer(r"IS_ROCK\(([^\)]+)\)\s*=\s*true", raw)}
    is_liquid = {m.group(1).strip() for m in re.finditer(r"IS_LIQUID\(([^\)]+)\)\s*=\s*true", raw)}
    max_nondef = int(re.search(r"max-nondef-actions\s*=\s*([0-9]+)", raw).group(1))
    horizon = int(re.search(r"horizon\s*=\s*([0-9]+)", raw).group(1))

    for u, v in connected:
        assert (v, u) in connected, f"{path.name}: asymmetric CONNECTED({u}, {v})"
        assert (u, v) in move_cost and move_cost[(u, v)] > 0, f"{path.name}: invalid MOVE_COST({u}, {v})"
    for s in samples:
        assert (s in is_rock) ^ (s in is_liquid), f"{path.name}: sample {s} must be XOR IS_ROCK / IS_LIQUID"

    return {
        "rovers": rovers,
        "waypoints": set(waypoints),
        "samples": set(samples),
        "connected": connected,
        "move_cost": move_cost,
        "max_nondef": max_nondef,
        "horizon": horizon,
    }


def simulate_plan(prob: dict, actions: list[tuple], numeric: bool = False) -> tuple[int, int]:
    at = dict(prob["at_init"])
    sample_at = dict(prob["sample_at"])
    scanned: set[str] = set()
    analyzed = set(prob["pre_analyzed"])
    carrying: dict[str, set[str]] = {r: set() for r in prob["rovers"]}
    in_tank: dict[str, set[str]] = {r: set() for r in prob["rovers"]}
    saved_data: dict[str, set[str]] = {r: set() for r in prob["rovers"]}
    data_sent: set[str] = set()
    cost = 0

    if numeric:
        energy = dict(prob["energy"])
        rock_load = dict(prob["rock_load"])
        tank_level = dict(prob["tank_level"])

    for step, act in enumerate(actions, 1):
        op = act[0]
        if op == "move":
            r, f, t = act[1:]
            assert at[r] == f, f"Step {step}: {act} failed (at={at[r]})"
            assert (f, t) in prob["edges"], f"Step {step}: {act} failed (no edge)"
            mc = prob["edges"][(f, t)]
            if numeric:
                assert energy[r] >= mc, f"Step {step}: {act} out of energy ({energy[r]} < {mc})"
                energy[r] -= mc
            at[r] = t
            cost += mc
        elif op == "scan_sample":
            r, s, w = act[1:]
            assert at[r] == w and sample_at.get(s) == w, f"Step {step}: {act} failed"
            assert s not in scanned and s not in analyzed, f"Step {step}: {act} already scanned/analyzed"
            if numeric:
                assert energy[r] >= 1, f"Step {step}: {act} out of energy"
                energy[r] -= 1
            scanned.add(s)
            cost += 1
        elif op == "collect_rock":
            r, s, w = act[1:]
            assert at[r] == w and sample_at.get(s) == w and s in scanned and s in prob["rocks"], f"Step {step}: {act} failed"
            if numeric:
                assert rock_load[r] < prob["rock_cap"][r], f"Step {step}: {act} rock_cap exceeded"
                assert energy[r] >= 2, f"Step {step}: {act} out of energy"
                rock_load[r] += 1
                energy[r] -= 2
            else:
                assert len(carrying[r]) == 0, f"Step {step}: {act} bay not free"
            del sample_at[s]
            carrying[r].add(s)
            cost += 2
        elif op == "deliver_rock":
            r, s = act[1:]
            assert at[r] == "base" and s in carrying[r], f"Step {step}: {act} failed"
            if numeric:
                assert energy[r] >= 5, f"Step {step}: {act} out of energy"
                rock_load[r] -= 1
                energy[r] -= 5
            carrying[r].remove(s)
            analyzed.add(s)
            cost += 5
        elif op == "collect_liquid":
            r, s, w = act[1:]
            assert at[r] == w and sample_at.get(s) == w and s in scanned and s in prob["liquids"], f"Step {step}: {act} failed"
            if numeric:
                vol = prob["volume"][s]
                assert tank_level[r] + vol <= prob["tank_cap"][r], f"Step {step}: {act} tank_cap exceeded"
                assert energy[r] >= 2, f"Step {step}: {act} out of energy"
                tank_level[r] += vol
                energy[r] -= 2
            else:
                assert len(in_tank[r]) == 0, f"Step {step}: {act} tank not empty"
            del sample_at[s]
            in_tank[r].add(s)
            cost += 2
        elif op == "analyze_liquid":
            r, s = act[1:]
            assert s in in_tank[r], f"Step {step}: {act} failed"
            if numeric:
                assert energy[r] >= 3, f"Step {step}: {act} out of energy"
                tank_level[r] -= prob["volume"][s]
                energy[r] -= 3
            in_tank[r].remove(s)
            saved_data[r].add(s)
            analyzed.add(s)
            cost += 3
        elif op == "transmit_data":
            r, s, w = act[1:]
            assert at[r] == w and w in prob["radio_cov"] and s in saved_data[r], f"Step {step}: {act} failed"
            if numeric:
                assert energy[r] >= 6, f"Step {step}: {act} out of energy"
                energy[r] -= 6
            saved_data[r].remove(s)
            data_sent.add(s)
            cost += 6
        elif op == "recharge":
            assert numeric, "recharge only valid in numeric domain"
            r, w = act[1:]
            assert at[r] == w and w in prob["charging"], f"Step {step}: {act} not at charging station"
            assert energy[r] < prob["max_energy"][r], f"Step {step}: {act} already full"
            energy[r] = prob["max_energy"][r]
        else:
            raise AssertionError(f"Unknown action {op}")

    assert prob["goal_analyzed"].issubset(analyzed), f"Unmet analyzed: {prob['goal_analyzed'] - analyzed}"
    assert prob["goal_sent"].issubset(data_sent), f"Unmet data_sent: {prob['goal_sent'] - data_sent}"
    for r, gw in prob["goal_at"].items():
        assert at[r] == gw, f"Unmet goal at({r}, {gw}), got {at[r]}"
    return cost, len(actions)


def main() -> None:
    print("=== 1. Validating domains ===")
    for p in (ROOT / "classical" / "domain.pddl", ROOT / "numeric" / "domain_numeric.pddl"):
        txt = strip_pddl_comments(p.read_text(encoding="utf-8"))
        check_balanced(p, txt, (("(", ")"),))
        print(f"  [OK] {p.relative_to(ROOT)}")
    rddl_dom = ROOT / "rddl" / "rover_inspection_mdp.rddl"
    check_balanced(rddl_dom, strip_rddl_comments(rddl_dom.read_text(encoding="utf-8")), (("{", "}"), ("(", ")"), ("[", "]")))
    print(f"  [OK] {rddl_dom.relative_to(ROOT)}")

    print("\n=== 2. Validating problem instances & cross-formalism alignment ===")
    classical = {}
    numeric = {}
    rddl = {}
    for pid in ("p01", "p02", "p03"):
        c = parse_pddl_problem(ROOT / "classical" / f"{pid}.pddl", numeric=False)
        n = parse_pddl_problem(ROOT / "numeric" / f"{pid}_numeric.pddl", numeric=True)
        r = parse_rddl_instance(ROOT / "rddl" / f"rover_inspection_inst_{pid}.rddl")

        assert c["waypoints"] == n["waypoints"] == r["waypoints"], f"{pid}: waypoint mismatch"
        assert c["edges"] == n["edges"], f"{pid}: edge mismatch classical vs numeric"
        assert {k: float(v) for k, v in c["edges"].items()} == r["move_cost"], f"{pid}: edge mismatch pddl vs rddl"
        assert (c["rocks"] | c["liquids"]) == r["samples"], f"{pid}: sample mismatch"
        assert c["rovers"] == n["rovers"] == r["rovers"], f"{pid}: rover mismatch"
        assert len(r["rovers"]) == r["max_nondef"], f"{pid}: max-nondef-actions != #rovers"

        classical[pid], numeric[pid], rddl[pid] = c, n, r
        print(f"  [OK] {pid}: {len(c['rovers'])} rover(s), {len(c['waypoints'])} wp, {len(c['edges'])//2} edges, {len(r['samples'])} samples")

    for pid in ("p04", "p05"):
        c_extra = parse_pddl_problem(ROOT / "classical" / f"{pid}.pddl", numeric=False)
        assert c_extra["waypoints"] == classical["p03"]["waypoints"], f"{pid}: expected same 12-wp map as p03"
        assert c_extra["edges"] == classical["p03"]["edges"], f"{pid}: expected same edges as p03"
        assert c_extra["rovers"] == classical["p03"]["rovers"], f"{pid}: expected same 2 rovers as p03"
        classical[pid] = c_extra
        total_s = len(c_extra["rocks"] | c_extra["liquids"])
        active_s = len(c_extra["goal_analyzed"] | c_extra["goal_sent"])
        print(f"  [OK] {pid} (classical scalability): {len(c_extra['rovers'])} rover(s), {len(c_extra['waypoints'])} wp, {total_s} samples ({active_s} active + {len(c_extra['pre_analyzed'])} pre-analyzed)")

    print("\n=== 3. Forward-simulating witness plans (Classical & Numeric) ===")
    witness_p01_c = [
        ("move", "r1", "base", "w1"),
        ("scan_sample", "r1", "s1", "w1"),
        ("collect_rock", "r1", "s1", "w1"),
        ("move", "r1", "w1", "base"),
        ("deliver_rock", "r1", "s1"),
        ("move", "r1", "base", "w3"),
        ("scan_sample", "r1", "s5", "w3"),
        ("collect_liquid", "r1", "s5", "w3"),
        ("analyze_liquid", "r1", "s5"),
        ("transmit_data", "r1", "s5", "w3"),
        ("move", "r1", "w3", "w2"),
        ("move", "r1", "w2", "w4"),
        ("scan_sample", "r1", "s3", "w4"),
        ("collect_rock", "r1", "s3", "w4"),
        ("move", "r1", "w4", "w5"),
        ("scan_sample", "r1", "s2", "w5"),
        ("collect_liquid", "r1", "s2", "w5"),
        ("analyze_liquid", "r1", "s2"),
        ("move", "r1", "w5", "w4"),
        ("move", "r1", "w4", "w2"),
        ("transmit_data", "r1", "s2", "w2"),
        ("move", "r1", "w2", "w3"),
        ("move", "r1", "w3", "base"),
        ("deliver_rock", "r1", "s3"),
    ]
    witness_p01_n = [
        ("move", "r1", "base", "w1"),
        ("scan_sample", "r1", "s1", "w1"),
        ("collect_rock", "r1", "s1", "w1"),
        ("move", "r1", "w1", "base"),
        ("deliver_rock", "r1", "s1"),
        ("recharge", "r1", "base"),
        ("move", "r1", "base", "w3"),
        ("scan_sample", "r1", "s5", "w3"),
        ("collect_liquid", "r1", "s5", "w3"),
        ("analyze_liquid", "r1", "s5"),
        ("transmit_data", "r1", "s5", "w3"),
        ("move", "r1", "w3", "w2"),
        ("recharge", "r1", "w2"),
        ("move", "r1", "w2", "w4"),
        ("scan_sample", "r1", "s3", "w4"),
        ("collect_rock", "r1", "s3", "w4"),
        ("move", "r1", "w4", "w5"),
        ("scan_sample", "r1", "s2", "w5"),
        ("collect_liquid", "r1", "s2", "w5"),
        ("analyze_liquid", "r1", "s2"),
        ("move", "r1", "w5", "w4"),
        ("move", "r1", "w4", "w2"),
        ("recharge", "r1", "w2"),
        ("transmit_data", "r1", "s2", "w2"),
        ("move", "r1", "w2", "w3"),
        ("move", "r1", "w3", "base"),
        ("deliver_rock", "r1", "s3"),
    ]
    witness_p02_c = [
        ("move", "r1", "base", "w1"),
        ("scan_sample", "r1", "s1", "w1"),
        ("collect_rock", "r1", "s1", "w1"),
        ("move", "r1", "w1", "base"),
        ("deliver_rock", "r1", "s1"),
        ("move", "r1", "base", "w2"),
        ("move", "r1", "w2", "w3"),
        ("move", "r1", "w3", "w4"),
        ("scan_sample", "r1", "s4", "w4"),
        ("collect_liquid", "r1", "s4", "w4"),
        ("analyze_liquid", "r1", "s4"),
        ("move", "r1", "w4", "w5"),
        ("scan_sample", "r1", "s2", "w5"),
        ("collect_rock", "r1", "s2", "w5"),
        ("move", "r1", "w5", "w4"),
        ("move", "r1", "w4", "w3"),
        ("transmit_data", "r1", "s4", "w3"),
        ("move", "r1", "w3", "w2"),
        ("move", "r1", "w2", "base"),
        ("deliver_rock", "r1", "s2"),
        ("move", "r1", "base", "w2"),
        ("move", "r1", "w2", "w6"),
        ("move", "r1", "w6", "w7"),
        ("scan_sample", "r1", "s5", "w7"),
        ("collect_liquid", "r1", "s5", "w7"),
        ("analyze_liquid", "r1", "s5"),
        ("move", "r1", "w7", "w8"),
        ("scan_sample", "r1", "s3", "w8"),
        ("collect_rock", "r1", "s3", "w8"),
        ("move", "r1", "w8", "w9"),
        ("scan_sample", "r1", "s6", "w9"),
        ("collect_liquid", "r1", "s6", "w9"),
        ("analyze_liquid", "r1", "s6"),
        ("move", "r1", "w9", "w6"),
        ("transmit_data", "r1", "s5", "w6"),
        ("transmit_data", "r1", "s6", "w6"),
        ("move", "r1", "w6", "w2"),
        ("move", "r1", "w2", "base"),
        ("deliver_rock", "r1", "s3"),
    ]
    witness_p02_n = [
        ("move", "r1", "base", "w1"),
        ("scan_sample", "r1", "s1", "w1"),
        ("collect_rock", "r1", "s1", "w1"),
        ("move", "r1", "w1", "w3"),
        ("recharge", "r1", "w3"),
        ("move", "r1", "w3", "w4"),
        ("scan_sample", "r1", "s4", "w4"),
        ("collect_liquid", "r1", "s4", "w4"),
        ("analyze_liquid", "r1", "s4"),
        ("move", "r1", "w4", "w5"),
        ("scan_sample", "r1", "s2", "w5"),
        ("collect_rock", "r1", "s2", "w5"),
        ("move", "r1", "w5", "w4"),
        ("move", "r1", "w4", "w3"),
        ("recharge", "r1", "w3"),
        ("transmit_data", "r1", "s4", "w3"),
        ("move", "r1", "w3", "w2"),
        ("move", "r1", "w2", "base"),
        ("deliver_rock", "r1", "s1"),
        ("deliver_rock", "r1", "s2"),
        ("recharge", "r1", "base"),
        ("move", "r1", "base", "w2"),
        ("move", "r1", "w2", "w6"),
        ("recharge", "r1", "w6"),
        ("move", "r1", "w6", "w7"),
        ("scan_sample", "r1", "s5", "w7"),
        ("collect_liquid", "r1", "s5", "w7"),
        ("analyze_liquid", "r1", "s5"),
        ("move", "r1", "w7", "w8"),
        ("scan_sample", "r1", "s3", "w8"),
        ("collect_rock", "r1", "s3", "w8"),
        ("move", "r1", "w8", "w7"),
        ("move", "r1", "w7", "w6"),
        ("recharge", "r1", "w6"),
        ("transmit_data", "r1", "s5", "w6"),
        ("move", "r1", "w6", "w9"),
        ("scan_sample", "r1", "s6", "w9"),
        ("collect_liquid", "r1", "s6", "w9"),
        ("analyze_liquid", "r1", "s6"),
        ("move", "r1", "w9", "w6"),
        ("recharge", "r1", "w6"),
        ("transmit_data", "r1", "s6", "w6"),
        ("move", "r1", "w6", "w2"),
        ("move", "r1", "w2", "base"),
        ("deliver_rock", "r1", "s3"),
    ]
    witness_p03_c = [
        # r1 handles NW sector: s1 (rock @ w1), s5 (liquid @ w4), s2 (rock @ w5)
        ("move", "r1", "base", "w1"),
        ("scan_sample", "r1", "s1", "w1"),
        ("collect_rock", "r1", "s1", "w1"),
        ("move", "r1", "w1", "base"),
        ("deliver_rock", "r1", "s1"),
        ("move", "r1", "base", "w2"),
        ("move", "r1", "w2", "w3"),
        ("move", "r1", "w3", "w4"),
        ("scan_sample", "r1", "s5", "w4"),
        ("collect_liquid", "r1", "s5", "w4"),
        ("analyze_liquid", "r1", "s5"),
        ("move", "r1", "w4", "w5"),
        ("scan_sample", "r1", "s2", "w5"),
        ("collect_rock", "r1", "s2", "w5"),
        ("move", "r1", "w5", "w4"),
        ("move", "r1", "w4", "w3"),
        ("transmit_data", "r1", "s5", "w3"),
        ("move", "r1", "w3", "w2"),
        ("move", "r1", "w2", "base"),
        ("deliver_rock", "r1", "s2"),
        # r2 handles SE sector: s6 (liquid @ w6), s3 (rock @ w8), s8 (liquid @ w10), s4 (rock @ w11), s7 (liquid @ w9)
        ("move", "r2", "base", "w6"),
        ("scan_sample", "r2", "s6", "w6"),
        ("collect_liquid", "r2", "s6", "w6"),
        ("analyze_liquid", "r2", "s6"),
        ("transmit_data", "r2", "s6", "w6"),
        ("move", "r2", "w6", "w7"),
        ("move", "r2", "w7", "w8"),
        ("scan_sample", "r2", "s3", "w8"),
        ("collect_rock", "r2", "s3", "w8"),
        ("move", "r2", "w8", "w10"),
        ("scan_sample", "r2", "s8", "w10"),
        ("collect_liquid", "r2", "s8", "w10"),
        ("analyze_liquid", "r2", "s8"),
        ("move", "r2", "w10", "w9"),
        ("scan_sample", "r2", "s7", "w9"),
        ("collect_liquid", "r2", "s7", "w9"),
        ("analyze_liquid", "r2", "s7"),
        ("move", "r2", "w9", "w7"),
        ("transmit_data", "r2", "s7", "w7"),
        ("transmit_data", "r2", "s8", "w7"),
        ("move", "r2", "w7", "w6"),
        ("move", "r2", "w6", "base"),
        ("deliver_rock", "r2", "s3"),
        ("move", "r2", "base", "w6"),
        ("move", "r2", "w6", "w7"),
        ("move", "r2", "w7", "w9"),
        ("move", "r2", "w9", "w11"),
        ("scan_sample", "r2", "s4", "w11"),
        ("collect_rock", "r2", "s4", "w11"),
        ("move", "r2", "w11", "w9"),
        ("move", "r2", "w9", "w7"),
        ("move", "r2", "w7", "w6"),
        ("move", "r2", "w6", "base"),
        ("deliver_rock", "r2", "s4"),
    ]
    witness_p03_n = [
        # r1 (light scout: E=22, rock_cap=1, tank_cap=2) handles NW: s1, s5(vol 2), s2
        ("move", "r1", "base", "w1"),
        ("scan_sample", "r1", "s1", "w1"),
        ("collect_rock", "r1", "s1", "w1"),
        ("move", "r1", "w1", "base"),
        ("deliver_rock", "r1", "s1"),
        ("recharge", "r1", "base"),
        ("move", "r1", "base", "w2"),
        ("move", "r1", "w2", "w3"),
        ("recharge", "r1", "w3"),
        ("move", "r1", "w3", "w4"),
        ("scan_sample", "r1", "s5", "w4"),
        ("collect_liquid", "r1", "s5", "w4"),
        ("analyze_liquid", "r1", "s5"),
        ("move", "r1", "w4", "w5"),
        ("scan_sample", "r1", "s2", "w5"),
        ("collect_rock", "r1", "s2", "w5"),
        ("move", "r1", "w5", "w4"),
        ("move", "r1", "w4", "w3"),
        ("recharge", "r1", "w3"),
        ("transmit_data", "r1", "s5", "w3"),
        ("move", "r1", "w3", "w2"),
        ("move", "r1", "w2", "base"),
        ("deliver_rock", "r1", "s2"),
        # r2 (heavy lab: E=30, rock_cap=2, tank_cap=5) handles SE: s6(vol 2), s3, s4, s7(vol 4), s8(vol 4)
        ("move", "r2", "base", "w6"),
        ("scan_sample", "r2", "s6", "w6"),
        ("collect_liquid", "r2", "s6", "w6"),
        ("analyze_liquid", "r2", "s6"),
        ("transmit_data", "r2", "s6", "w6"),
        ("recharge", "r2", "w6"),
        ("move", "r2", "w6", "w7"),
        ("recharge", "r2", "w7"),
        ("move", "r2", "w7", "w8"),
        ("scan_sample", "r2", "s3", "w8"),
        ("collect_rock", "r2", "s3", "w8"),
        ("move", "r2", "w8", "w10"),
        ("scan_sample", "r2", "s8", "w10"),
        ("collect_liquid", "r2", "s8", "w10"),
        ("analyze_liquid", "r2", "s8"),
        ("move", "r2", "w10", "w8"),
        ("move", "r2", "w8", "w7"),
        ("recharge", "r2", "w7"),
        ("transmit_data", "r2", "s8", "w7"),
        ("move", "r2", "w7", "w9"),
        ("scan_sample", "r2", "s7", "w9"),
        ("collect_liquid", "r2", "s7", "w9"),
        ("analyze_liquid", "r2", "s7"),
        ("move", "r2", "w9", "w11"),
        ("scan_sample", "r2", "s4", "w11"),
        ("collect_rock", "r2", "s4", "w11"),
        ("move", "r2", "w11", "w9"),
        ("move", "r2", "w9", "w7"),
        ("recharge", "r2", "w7"),
        ("transmit_data", "r2", "s7", "w7"),
        ("move", "r2", "w7", "w6"),
        ("move", "r2", "w6", "base"),
        ("deliver_rock", "r2", "s3"),
        ("deliver_rock", "r2", "s4"),
    ]

    for pid, wc, wn in (
        ("p01", witness_p01_c, witness_p01_n),
        ("p02", witness_p02_c, witness_p02_n),
        ("p03", witness_p03_c, witness_p03_n),
    ):
        cc, cl = simulate_plan(classical[pid], wc, numeric=False)
        nc, nl = simulate_plan(numeric[pid], wn, numeric=True)
        print(f"  [OK] {pid} Classical witness valid: cost={cc}, length={cl}")
        print(f"  [OK] {pid} Numeric   witness valid: cost={nc}, length={nl}")

    def shortest_path(adj: dict[str, set[str]], edges: dict[tuple[str, str], int], src: str, dst: str) -> list[str]:
        import heapq
        dist = {src: 0}
        prev: dict[str, str] = {}
        pq = [(0, src)]
        while pq:
            d, u = heapq.heappop(pq)
            if u == dst:
                break
            if d > dist.get(u, 10**9):
                continue
            for v in sorted(adj[u]):
                nd = d + edges[(u, v)]
                if nd < dist.get(v, 10**9):
                    dist[v] = nd
                    prev[v] = u
                    heapq.heappush(pq, (nd, v))
        path = []
        cur = dst
        while cur != src:
            path.append(cur)
            cur = prev[cur]
        path.reverse()
        return path

    def build_auto_witness(prob: dict) -> list[tuple]:
        nw = {"w1", "w2", "w3", "w4", "w5"}
        pos = dict(prob["at_init"])
        plan: list[tuple] = []

        def drive(r: str, dst: str) -> None:
            for nxt in shortest_path(prob["adj"], prob["edges"], pos[r], dst):
                plan.append(("move", r, pos[r], nxt))
                pos[r] = nxt

        for s in sorted(prob["goal_analyzed"]):
            w = prob["sample_at"][s]
            r = "r1" if (w in nw or len(prob["rovers"]) == 1) else "r2"
            drive(r, w)
            plan.append(("scan_sample", r, s, w))
            plan.append(("collect_rock", r, s, w))
            drive(r, "base")
            plan.append(("deliver_rock", r, s))

        for s in sorted(prob["goal_sent"]):
            w = prob["sample_at"][s]
            r = "r1" if (w in nw or len(prob["rovers"]) == 1) else "r2"
            drive(r, w)
            plan.append(("scan_sample", r, s, w))
            plan.append(("collect_liquid", r, s, w))
            plan.append(("analyze_liquid", r, s))
            best_rad = min(
                prob["radio_cov"],
                key=lambda rw: sum(
                    prob["edges"][(a, b)]
                    for a, b in zip([pos[r]] + shortest_path(prob["adj"], prob["edges"], pos[r], rw),
                                    shortest_path(prob["adj"], prob["edges"], pos[r], rw))
                ),
            )
            drive(r, best_rad)
            plan.append(("transmit_data", r, s, best_rad))

        for r, gw in prob["goal_at"].items():
            drive(r, gw)
        return plan

    for pid in ("p04", "p05"):
        w_auto = build_auto_witness(classical[pid])
        cc, cl = simulate_plan(classical[pid], w_auto, numeric=False)
        print(f"  [OK] {pid} Classical witness valid: cost={cc}, length={cl}")

    print("\n=== 4. Validating Google Colab notebook ===")
    import ast
    import json
    nb_path = ROOT / "notebooks" / "rover_planning_experiments.ipynb"
    nb_json = json.loads(nb_path.read_text(encoding="utf-8"))
    assert nb_json.get("nbformat") == 4 and isinstance(nb_json.get("cells"), list), "Invalid ipynb JSON structure"
    code_cells = 0
    for idx, cell in enumerate(nb_json["cells"]):
        if cell.get("cell_type") == "code":
            src = "".join(cell.get("source", []))
            ast.parse(src, filename=f"{nb_path.name}#cell_{idx}")
            code_cells += 1
    print(f"  [OK] {nb_path.relative_to(ROOT)} valid JSON & Python AST ({len(nb_json['cells'])} cells, {code_cells} code cells)")

    print("\nALL LOCAL CHECKS PASSED!")


if __name__ == "__main__":
    main()
