; Medium instance: 1 rover, 10 waypoints, 7 samples (6 active + 1 pre-analyzed)
; shadow zone = {w4, w5, w7, w8, w9}
; edges (energy):
;   base-w1 2, base-w2 3, w1-w3 3, w2-w3 2, w1-w4 5 (steep shortcut), w3-w4 3, w4-w5 2,
;   w2-w6 3, w3-w6 4, w4-w6 6 (canyon ridge), w6-w7 3, w7-w8 2, w6-w9 4, w8-w9 2

(define (problem rover_p02)
  (:domain rover_inspection)

  (:objects
    r1 - rover
    w1 w2 w3 w4 w5 w6 w7 w8 w9 - waypoint  ; base is a constant in the domain
    s1 s2 s3 s7 - rock
    s4 s5 s6 - liquid
  )

  (:init
    (at r1 base)
    (bay_free r1)
    (tank_empty r1)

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
    (sample_at s4 w4)
    (sample_at s5 w7)
    (sample_at s6 w9)
    (sample_at s7 w2) (analyzed s7)        ; examined in a past mission -> ignored by scan_sample

    (= (total-cost) 0)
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

  (:metric minimize (total-cost))
)
