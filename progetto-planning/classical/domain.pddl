; Rover inspection - classical STRIPS model (with typing, negative preconditions, action costs)
; total-cost represents total energy spent by the rover

(define (domain rover_inspection)
  (:requirements :strips :typing :negative-preconditions :action-costs)

  (:types
    rover waypoint sample - object
    rock liquid - sample
  )

  (:constants
    base - waypoint                        ; shared base location (not redeclared in :objects)
  )

  (:predicates
    ; map
    (at ?r - rover ?w - waypoint)
    (connected ?from ?to - waypoint)       ; directed edge: two-way paths are declared in both directions
    (radio_coverage ?w - waypoint)         ; omitted on waypoints inside a radio shadow zone

    ; samples
    (sample_at ?s - sample ?w - waypoint)
    (scanned ?s - sample)
    (analyzed ?s - sample)                 ; already true in :init for samples examined in past missions

    ; rock bay: bay_free blocks loading a 2nd rock, carrying_rock tracks WHICH rock is on board
    (bay_free ?r - rover)
    (carrying_rock ?r - rover ?s - rock)

    ; liquid system: tank_empty blocks pumping a 2nd liquid before flushing, saved_data waits for radio uplink
    (tank_empty ?r - rover)
    (in_tank ?r - rover ?s - liquid)
    (saved_data ?r - rover ?s - liquid)
    (data_sent ?s - liquid)
  )

  (:functions
    (move_cost ?from ?to - waypoint)       ; energy cost of the edge (weighted graph)
    (total-cost)
  )

  ; energy costs: move = edge weight, scan 1, collect 2, analyze 3, deliver 5, transmit 6

  (:action move
    :parameters (?r - rover ?from ?to - waypoint)
    :precondition (and
      (at ?r ?from)
      (connected ?from ?to)
    )
    :effect (and
      (not (at ?r ?from))
      (at ?r ?to)
      (increase (total-cost) (move_cost ?from ?to))
    )
  )

  ; sensor check required before collecting; samples with (analyzed ?s) are skipped
  (:action scan_sample
    :parameters (?r - rover ?s - sample ?w - waypoint)
    :precondition (and
      (at ?r ?w)
      (sample_at ?s ?w)
      (not (scanned ?s))
      (not (analyzed ?s))
    )
    :effect (and
      (scanned ?s)
      (increase (total-cost) 1)
    )
  )

  (:action collect_rock
    :parameters (?r - rover ?s - rock ?w - waypoint)
    :precondition (and
      (at ?r ?w)
      (sample_at ?s ?w)
      (scanned ?s)
      (bay_free ?r)
    )
    :effect (and
      (not (sample_at ?s ?w))
      (not (bay_free ?r))
      (carrying_rock ?r ?s)
      (increase (total-cost) 2)
    )
  )

  (:action deliver_rock
    :parameters (?r - rover ?s - rock)
    :precondition (and
      (at ?r base)
      (carrying_rock ?r ?s)
    )
    :effect (and
      (not (carrying_rock ?r ?s))
      (bay_free ?r)
      (analyzed ?s)
      (increase (total-cost) 5)
    )
  )

  (:action collect_liquid
    :parameters (?r - rover ?s - liquid ?w - waypoint)
    :precondition (and
      (at ?r ?w)
      (sample_at ?s ?w)
      (scanned ?s)
      (tank_empty ?r)
    )
    :effect (and
      (not (sample_at ?s ?w))
      (not (tank_empty ?r))
      (in_tank ?r ?s)
      (increase (total-cost) 2)
    )
  )

  ; on-board lab: analyzes anywhere, saves results in memory, and empties the tank immediately
  (:action analyze_liquid
    :parameters (?r - rover ?s - liquid)
    :precondition (in_tank ?r ?s)
    :effect (and
      (not (in_tank ?r ?s))
      (tank_empty ?r)
      (saved_data ?r ?s)
      (analyzed ?s)
      (increase (total-cost) 3)
    )
  )

  (:action transmit_data
    :parameters (?r - rover ?s - liquid ?w - waypoint)
    :precondition (and
      (at ?r ?w)
      (radio_coverage ?w)
      (saved_data ?r ?s)
    )
    :effect (and
      (not (saved_data ?r ?s))
      (data_sent ?s)
      (increase (total-cost) 6)
    )
  )
)
