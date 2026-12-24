; Test instance: 1 rover, 6 waypoints, shadow zone = {w4, w5}
; edges (energy): base-w1 2, base-w3 3, w1-w2 4, w3-w2 2, w2-w4 3, w4-w5 2, w1-w4 6 (steep slope)

(define (problem rover_p01)
  (:domain rover_inspection)

  (:objects
    r1 - rover
    w1 w2 w3 w4 w5 - waypoint              ; base is a constant in the domain
    s1 s3 s4 - rock
    s2 s5 - liquid
  )

  (:init
    (at r1 base)
    (bay_free r1)
    (tank_empty r1)

    (radio_coverage base) (radio_coverage w1) (radio_coverage w2) (radio_coverage w3)

    (connected base w1) (connected w1 base) (= (move_cost base w1) 2) (= (move_cost w1 base) 2)
    (connected base w3) (connected w3 base) (= (move_cost base w3) 3) (= (move_cost w3 base) 3)
    (connected w1 w2)   (connected w2 w1)   (= (move_cost w1 w2) 4)   (= (move_cost w2 w1) 4)
    (connected w3 w2)   (connected w2 w3)   (= (move_cost w3 w2) 2)   (= (move_cost w2 w3) 2)
    (connected w2 w4)   (connected w4 w2)   (= (move_cost w2 w4) 3)   (= (move_cost w4 w2) 3)
    (connected w4 w5)   (connected w5 w4)   (= (move_cost w4 w5) 2)   (= (move_cost w5 w4) 2)
    (connected w1 w4)   (connected w4 w1)   (= (move_cost w1 w4) 6)   (= (move_cost w4 w1) 6)

    (sample_at s1 w1)
    (sample_at s2 w5)
    (sample_at s3 w4)
    (sample_at s4 w2) (analyzed s4)        ; examined in a past mission -> ignored by scan_sample
    (sample_at s5 w3)

    (= (total-cost) 0)
  )

  (:goal (and
    (analyzed s1)
    (analyzed s3)
    (data_sent s2)
    (data_sent s5)
    (at r1 base)
  ))

  (:metric minimize (total-cost))
)
