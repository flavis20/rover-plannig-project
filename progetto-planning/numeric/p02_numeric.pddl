; Medium numeric instance: same map and samples as classical p02
; shadow zone = {w4, w5, w7, w8, w9}, charging stations = {base, w3, w6}

(define (problem rover_numeric_p02)
  (:domain rover_inspection_numeric)

  (:objects
    r1 - rover
    w1 w2 w3 w4 w5 w6 w7 w8 w9 - waypoint  ; base is a constant in the domain
    s1 s2 s3 s7 - rock
    s4 s5 s6 - liquid
  )

  (:init
    (at r1 base)
    (= (energy r1) 24)
    (= (max_energy r1) 24)
    (= (rock_load r1) 0)
    (= (rock_capacity r1) 2)
    (= (tank_level r1) 0)
    (= (tank_capacity r1) 4)

    (charging_station base) (charging_station w3) (charging_station w6)
    (radio_coverage base) (radio_coverage w1) (radio_coverage w2)
    (radio_coverage w3) (radio_coverage w6)

    (connected base w1) (connected w1 base) (= (move_cost base w1) 2) (= (move_cost w1 base) 2)
    (connected base w2) (connected w2 base) (= (move_cost base w2) 3) (= (move_cost w2 base) 3)
    (connected w1 w3)   (connected w3 w1)   (= (move_cost w1 w3) 3)   (= (move_cost w3 w1) 3)
    (connected w2 w3)   (connected w3 w2)   (= (move_cost w2 w3) 2)   (= (move_cost w3 w2) 2)
    (connected w1 w4)   (connected w4 w1)   (= (move_cost w1 w4) 5)   (= (move_cost w4 w1) 5)
    (connected w3 w4)   (connected w4 w3)   (= (move_cost w3 w4) 3)   (= (move_cost w4 w3) 3)
    (connected w4 w5)   (connected w5 w4)   (= (move_cost w4 w5) 2)   (= (move_cost w5 w4) 2)
    (connected w2 w6)   (connected w6 w2)   (= (move_cost w2 w6) 3)   (= (move_cost w6 w2) 3)
    (connected w3 w6)   (connected w6 w3)   (= (move_cost w3 w6) 4)   (= (move_cost w6 w3) 4)
    (connected w4 w6)   (connected w6 w4)   (= (move_cost w4 w6) 6)   (= (move_cost w6 w4) 6)
    (connected w6 w7)   (connected w7 w6)   (= (move_cost w6 w7) 3)   (= (move_cost w7 w6) 3)
    (connected w7 w8)   (connected w8 w7)   (= (move_cost w7 w8) 2)   (= (move_cost w8 w7) 2)
    (connected w6 w9)   (connected w9 w6)   (= (move_cost w6 w9) 4)   (= (move_cost w9 w6) 4)
    (connected w8 w9)   (connected w9 w8)   (= (move_cost w8 w9) 2)   (= (move_cost w9 w8) 2)

    (sample_at s1 w1)
    (sample_at s2 w5)
    (sample_at s3 w8)
    (sample_at s4 w4) (= (volume s4) 2)
    (sample_at s5 w7) (= (volume s5) 3)
    (sample_at s6 w9) (= (volume s6) 3)
    (sample_at s7 w2) (analyzed s7)        ; examined in a past mission -> ignored by scan_sample

    (= (energy_spent) 0)
  )

  (:goal (and
    (analyzed s1)
    (analyzed s2)
    (analyzed s3)
    (data_sent s4)
    (data_sent s5)
    (data_sent s6)
    (at r1 base)
  ))

  (:metric minimize (energy_spent))
)
