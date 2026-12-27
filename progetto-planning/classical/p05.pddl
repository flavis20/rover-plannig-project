; XL scalability instance: 2 rovers, 12 waypoints (same map as p03/p04), 30 samples (27 active + 3 pre-analyzed)
; Systematic object scaling on fixed map topology (p03: 9 -> p04: 20 -> p05: 30 samples)
; shadow zone = {w4, w5, w8, w9, w10, w11}

(define (problem rover_p05)
  (:domain rover_inspection)

  (:objects
    r1 r2 - rover
    w1 w2 w3 w4 w5 w6 w7 w8 w9 w10 w11 - waypoint  ; base is a constant in the domain
    s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 s11 s12 s13 s28 s29 - rock
    s14 s15 s16 s17 s18 s19 s20 s21 s22 s23 s24 s25 s26 s27 s30 - liquid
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

    ; Active rocks (13)
    (sample_at s1 w1)
    (sample_at s2 w2)
    (sample_at s3 w3)
    (sample_at s4 w4)
    (sample_at s5 w5)
    (sample_at s6 w5)
    (sample_at s7 w6)
    (sample_at s8 w7)
    (sample_at s9 w8)
    (sample_at s10 w9)
    (sample_at s11 w10)
    (sample_at s12 w11)
    (sample_at s13 w11)

    ; Active liquids (14)
    (sample_at s14 w1)
    (sample_at s15 w3)
    (sample_at s16 w4)
    (sample_at s17 w4)
    (sample_at s18 w5)
    (sample_at s19 w5)
    (sample_at s20 w6)
    (sample_at s21 w7)
    (sample_at s22 w8)
    (sample_at s23 w8)
    (sample_at s24 w9)
    (sample_at s25 w10)
    (sample_at s26 w10)
    (sample_at s27 w11)

    ; Pre-analyzed in past missions (3) -> skipped by scan_sample
    (sample_at s28 w1) (analyzed s28)
    (sample_at s29 w7) (analyzed s29)
    (sample_at s30 w2) (analyzed s30)

    (= (total-cost) 0)
  )

  (:goal (and
    (analyzed s1) (analyzed s2) (analyzed s3) (analyzed s4)
    (analyzed s5) (analyzed s6) (analyzed s7) (analyzed s8)
    (analyzed s9) (analyzed s10) (analyzed s11) (analyzed s12)
    (analyzed s13)
    (data_sent s14) (data_sent s15) (data_sent s16) (data_sent s17)
    (data_sent s18) (data_sent s19) (data_sent s20) (data_sent s21)
    (data_sent s22) (data_sent s23) (data_sent s24) (data_sent s25)
    (data_sent s26) (data_sent s27)
    (at r1 base)
    (at r2 base)
  ))

  (:metric minimize (total-cost))
)
