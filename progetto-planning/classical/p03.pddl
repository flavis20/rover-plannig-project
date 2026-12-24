; Hard instance: 2 rovers, 12 waypoints, 9 samples (8 active + 1 pre-analyzed)
; shadow zone = {w4, w5, w8, w9, w10, w11}
; edges (energy):
;   NW sector: base-w1 2, base-w2 3, w1-w3 3, w2-w3 2, w1-w4 6, w3-w4 3, w4-w5 2
;   SE sector: base-w6 3, w2-w6 3, w6-w7 3, w6-w8 4, w7-w8 2, w7-w9 3,
;              w8-w10 3, w9-w10 2, w9-w11 3, w10-w11 2
;   Bridge:    w3-w7 5

(define (problem rover_p03)
  (:domain rover_inspection)

  (:objects
    r1 r2 - rover
    w1 w2 w3 w4 w5 w6 w7 w8 w9 w10 w11 - waypoint  ; base is a constant in the domain
    s1 s2 s3 s4 s9 - rock
    s5 s6 s7 s8 - liquid
  )

  (:init
    (at r1 base) (bay_free r1) (tank_empty r1)
    (at r2 base) (bay_free r2) (tank_empty r2)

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
    (sample_at s5 w4)
    (sample_at s6 w6)
    (sample_at s7 w9)
    (sample_at s8 w10)
    (sample_at s9 w2) (analyzed s9)        ; examined in a past mission -> ignored by scan_sample

    (= (total-cost) 0)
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

  (:metric minimize (total-cost))
)
