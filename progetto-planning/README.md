# Rover Inspection Planning Project

Progetto di pianificazione automatica centrato su un **rover planetario per l'ispezione e la raccolta di campioni di rocce e liquidi**, modellato in **Classical PDDL** ed esteso con due varianti avanzate:

1. **Numeric Planning (`numeric/`)**: batteria ricaricabile e capacità numeriche di carico/serbatoio (con rover eterogenei su `p03`), risolto con **ENHSP**.
2. **Probabilistic Planning (`rddl/`)**: modello MDP in **RDDL** con incertezza su trazione (`SLIP_PROB`), sensori di scansione (`SCAN_SUCCESS_PROB`) e trasmissione radio (`TX_SUCCESS_PROB`), valutato con **pyRDDLGym**.

---

## Struttura della cartella

```text
progetto-planning/
├── README.md
├── classical/
│   ├── domain.pddl
│   ├── p01.pddl
│   ├── p02.pddl
│   ├── p03.pddl
│   ├── p04.pddl
│   └── p05.pddl
├── numeric/
│   ├── domain_numeric.pddl
│   ├── p01_numeric.pddl
│   ├── p02_numeric.pddl
│   └── p03_numeric.pddl
├── rddl/
│   ├── rover_inspection_mdp.rddl
│   ├── rover_inspection_inst_p01.rddl
│   ├── rover_inspection_inst_p02.rddl
│   └── rover_inspection_inst_p03.rddl
├── scripts/
│   └── validate_local.py
└── notebooks/
    └── rover_planning_experiments.ipynb
```

---

## Panoramica del dominio

- **Rocce vs Liquidi (pipeline asimmetrica)**:
  - **Rocce**: `scan_sample` → `collect_rock` → trasporto alla costante `base` → `deliver_rock` → `(analyzed ?s)`.
  - **Liquidi**: `scan_sample` → `collect_liquid` → `analyze_liquid` (eseguibile ovunque, svuota il serbatoio e salva i dati in memoria) → `transmit_data` da un waypoint con `(radio_coverage ?w)` → `(data_sent ?s)`.
- **Zone d'ombra radio**: i waypoint senza `radio_coverage` obbligano il rover a tornare in copertura prima di trasmettere i dati dei liquidi.
- **Campioni pre-analizzati**: presenti con `(analyzed ?s)` nello stato iniziale; vengono saltati da `scan_sample` grazie alla precondizione negativa `(not (analyzed ?s))`.
- **Costi energetici (identici in tutti i formalismi)**: `move = move_cost(from, to)`, `scan = 1`, `collect = 2`, `analyze = 3`, `deliver = 5`, `transmit = 6`.

---

## Progressione delle istanze (`p01`–`p05`)

Le istanze **`p01`, `p02`, `p03`** condividono **esattamente** la stessa mappa, i costi degli archi, le zone d'ombra radio e le posizioni dei campioni tra Classical, Numeric e RDDL.  
Per il modello principale **Classical PDDL**, le istanze **`p04` (20 campioni)** e **`p05` (30 campioni)** mantengono fissa la topologia a 12 waypoint e 2 rover di `p03` aumentando **sistematicamente** il numero di campioni (`9 → 20 → 30`), così da valutare la scalabilità delle euristiche al crescere degli oggetti.

| Istanza | Rover | Waypoint | Archi | Campioni (attivi + pre-analizzati) | Zone d'ombra radio | Stazioni di ricarica (Numeric) |
| :--- | :---: | :---: | :---: | :---: | :--- | :--- |
| **`p01`** (Facile) | 1 | 6 | 7 | 5 (4 + `s4`) | `{w4, w5}` | `{base, w2}` |
| **`p02`** (Media) | 1 | 10 | 14 | 7 (6 + `s7`) | `{w4, w5, w7, w8, w9}` | `{base, w3, w6}` |
| **`p03`** (Difficile) | 2 | 12 | 18 | 9 (8 + `s9`) | `{w4, w5, w8, w9, w10, w11}` | `{base, w3, w6, w7}` |
| **`p04`** (Large — solo Classical) | 2 | 12 | 18 | **20** (18 + 2) | `{w4, w5, w8, w9, w10, w11}` | — |
| **`p05`** (XL — solo Classical) | 2 | 12 | 18 | **30** (27 + 3) | `{w4, w5, w8, w9, w10, w11}` | — |

In **`p03_numeric.pddl`** i due rover sono **eterogenei**:
- `r1` (scout leggero): `energy = 22`, `rock_capacity = 1`, `tank_capacity = 2`
- `r2` (laboratorio pesante): `energy = 30`, `rock_capacity = 2`, `tank_capacity = 5` (unico rover in grado di raccogliere i liquidi `s7` e `s8` da `4L`)

---

## Adattamenti e trade-off tra i formalismi (per la presentazione)

1. **Classical PDDL (`:strips :typing :negative-preconditions :action-costs`)**
   - Capacità binarie (`bay_free`, `tank_empty`) e batteria infinita (il costo `total-cost` è minimizzato ma non limita la fattibilità).
   - Le precondizioni negative (`(not (scanned ?s))`, `(not (analyzed ?s))`) sono gestite direttamente da Fast Downward in traduzione SAS+; per una formulazione STRIPS pura senza `:negative-preconditions` basterebbe introdurre un predicato duale `(unscanned ?s)` rimosso da `scan_sample` e non dichiarare `(unscanned ?s)` per i campioni pre-analizzati.
2. **Numeric PDDL (`:fluents`)**
   - Sostituisce `bay_free` e `tank_empty` con fluenti numerici (`rock_load < rock_capacity`, `tank_level + volume <= tank_capacity`).
   - Introduce una batteria finita (`energy`), l'azione `recharge` sulle `charging_station` e la metrica `energy_spent`.
   - Trade-off: maggiore espressività e piani realistici (es. `r1` può trasportare 2 rocce insieme su `p01/p02`, e solo `r2` gestisce i liquidi grandi su `p03`), ma spazio di ricerca più ampio e necessità di solver numerici come ENHSP.
3. **Probabilistic Planning — RDDL (`rover_inspection_mdp.rddl`)**
   - Nessun sottotipo nativo in RDDL: `rock`/`liquid` sono codificati con i non-fluent `IS_ROCK` / `IS_LIQUID`.
   - Incertezza modellata su 3 azioni: `move` (`SLIP_PROB`), `scan_sample` (`SCAN_SUCCESS_PROB = 0.85`), `transmit_data` (`TX_SUCCESS_PROB`). Le azioni fallite consumano comunque energia.
   - Rifiniture introdotte per solidità e compatibilità:
     - Espressioni tipizzate rigorose `if (...) then ... else 0.0` (compatibili sia con `pyRDDLGym` sia con parser più rigidi).
     - `BASE_PENALTY`: penalità attiva solo dopo il completamento di tutti i campioni, per allineare l'obiettivo RDDL al goal PDDL `(at ?r base)`.
     - **Vincoli di concorrenza multi-rover** (`action-preconditions`): al più 1 azione per rover per step (evita `Bernoulli(p > 1)` su `slipped`) e al più 1 rover che raccoglie lo stesso campione nello stesso step.
   - Trade-off: la reward non è un goal hard, ma un compromesso tra costi attesi e penalità per campioni incompleti; strategie che ignorano il rischio (come il routing puramente deterministico su `w1-w4` o la trasmissione da `w2`/`w6`) pagano più fallimenti e meno reward attesa.

---

## Eseguire gli esperimenti su Google Colab

1. Carica l'intera cartella `progetto-planning` su Google Drive in `MyDrive/progetto-planning` (oppure comprimila in `progetto-planning.zip`).
2. Apri [`notebooks/rover_planning_experiments.ipynb`](notebooks/rover_planning_experiments.ipynb) con **Google Colab**.
3. Esegui tutte le celle (`Runtime -> Run all`): il notebook installa automaticamente `Fast Downward`, `ENHSP` (e Java se necessario) e `pyRDDLGym`.
4. Al termine troverai in `results/`:
   - `classical_results.csv`, `numeric_results.csv`, `classical_vs_numeric.csv`, `rddl_results.csv`
   - `plans/` con tutti i piani salvati
   - `plots/` con 4 grafici a 300 DPI pronti per le slide:
     - `01_classical_heuristics.png`
     - `02_numeric_vs_classical.png`
     - `03_rddl_policies.png`
     - `04_instance_maps.png`
   - `results.zip` scaricato automaticamente dal browser.

---

## Validazione locale

Per verificare in locale sintassi, coerenza cross-formalismo, connettività, piani testimone (`p01`, `p02`, `p03`) e validità del notebook:

```powershell
python scripts/validate_local.py
```
