; Hard numeric instance: same map and samples as classical p03
; Heterogeneous rovers:
;   r1 (light scout): energy 22, rock_capacity 1, tank_capacity 2
;   r2 (heavy lab):   energy 30, rock_capacity 2, tank_capacity 5 (only r2 can collect s7 and s8!)
; shadow zone = {w4, w5, w8, w9, w10, w11}, charging stations = {base, w3, w6, w7}

(define (problem rover_numeric_p03)
  (:domain rover_inspection_numeric)

  (:objects
    r1 r2 - rover
    w1 w2 w3 w4 w5 w6 w7 w8 w9 w10 w11 - waypoint  ; base is a constant in the domain
    s1 s2 s3 s4 s9 - rock
    s5 s6 s7 s8 - liquid
  )

  (:init
    ; Light scout rover
    (at r1 base)
    (= (energy r1) 22)
    (= (max_energy r1) 22)
    (= (rock_load r1) 0)
    (= (rock_capacity r1) 1)
    (= (tank_level r1) 0)
    (= (tank_capacity r1) 2)

    ; Heavy lab rover
    (at r2 base)
    (= (energy r2) 30)
    (= (max_energy r2) 30)
    (= (rock_load r2) 0)
    (= (rock_capacity r2) 2)
    (= (tank_level r2) 0)
    (= (tank_capacity r2) 5)

    (charging_station base) (charging_station w3)
    (charging_station w6)   (charging_station w7)

    (radio_coverage base) (radio_coverage w1) (radio_coverage w2)
    (radio_coverage w3)   (radio_coverage w6) (radio_coverage w7)

    ; NW sector
    (connected base w1) (connected w1 base) (= (move_cost base w1) 2) (= (move_cost w1 base) 2)
    (connected base w2) (connected w2 base) (= (move_cost base w2) 3) (= (move_cost w2 base) 3)
    (connected w1 w3)   (connected w3 w1)   (= (move_cost w1 w3) 3)   (= (move_cost w3 w1) 3)
    (connected w2 w3)   (connected w3 w2)   (= (move_cost w2 w3) 2)   (= (move_cost w3 w2) 2)
    (connected w1 w4)   (connected w4 w1)   (= (move_cost w1 w4) 6)   (= (move_cost w4 w1) 6)
    (connected w3 w4)   (connected w4 w3)   (= (move_cost w3 w4) 3)   (= (move_cost w4 w3) 3)
    (connected w4 w5)   (connected w5 w4)   (= (move_cost w4 w5) 2)   (= (move_cost w5 w4) 2)

    ; SE sector
    (connected base w6) (connected w6 base) (= (move_cost base w6) 3) (= (move_cost w6 base) 3)
    (connected w2 w6)   (connected w6 w2)   (= (move_cost w2 w6) 3)   (= (move_cost w6 w2) 3)
    (connected w6 w7)   (connected w7 w6)   (= (move_cost w6 w7) 3)   (= (move_cost w7 w6) 3)
    (connected w6 w8)   (connected w8 w6)   (= (move_cost w6 w8) 4)   (= (move_cost w8 w6) 4)
    (connected w7 w8)   (connected w8 w7)   (= (move_cost w7 w8) 2)   (= (move_cost w8 w7) 2)
    (connected w7 w9)   (connected w9 w7)   (= (move_cost w7 w9) 3)   (= (move_cost w9 w7) 3)
    (connected w8 w10)  (connected w10 w8)  (= (move_cost w8 w10) 3)  (= (move_cost w10 w8) 3)
    (connected w9 w10)  (connected w10 w9)  (= (move_cost w9 w10) 2)  (= (move_cost w10 w9) 2)
    (connected w9 w11)  (connected w11 w9)  (= (move_cost w9 w11) 3)  (= (move_cost w11 w9) 3)
    (connected w10 w11) (connected w11 w10) (= (move_cost w10 w11) 2) (= (move_cost w11 w10) 2)

    ; Bridge
    (connected w3 w7)   (connected w7 w3)   (= (move_cost w3 w7) 5)   (= (move_cost w7 w3) 5)

    (sample_at s1 w1)
    (sample_at s2 w5)
    (sample_at s3 w8)
    (sample_at s4 w11)
    (sample_at s5 w4)  (= (volume s5) 2)
    (sample_at s6 w6)  (= (volume s6) 2)
    (sample_at s7 w9)  (= (volume s7) 4)
    (sample_at s8 w10) (= (volume s8) 4)
    (sample_at s9 w2) (analyzed s9)        ; examined in a past mission -> ignored by scan_sample

    (= (energy_spent) 0)
  )

  (:goal (and
    (analyzed s1)
    (analyzed s2)
    (analyzed s3)
    (analyzed s4)
    (data_sent s5)
    (data_sent s6)
    (data_sent s7)
    (data_sent s8)
    (at r1 base)
    (at r2 base)
  ))

  (:metric minimize (energy_spent))
)
