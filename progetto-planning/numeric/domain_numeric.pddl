; Rover inspection - numeric variant (STRIPS + numeric fluents, planner: ENHSP)
; Replaces boolean bay_free / tank_empty with numeric capacities and adds
; a rechargeable battery (recharged only at charging_station waypoints)

(define (domain rover_inspection_numeric)
  (:requirements :strips :typing :negative-preconditions :fluents)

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
    (connected ?from ?to - waypoint)
    (radio_coverage ?w - waypoint)         ; omitted on waypoints inside a radio shadow zone
    (charging_station ?w - waypoint)

    ; samples
    (sample_at ?s - sample ?w - waypoint)
    (scanned ?s - sample)
    (analyzed ?s - sample)                 ; already true in :init for samples examined in past missions

    ; on-board state (capacities are checked via rock_load and tank_level functions)
    (carrying_rock ?r - rover ?s - rock)
    (in_tank ?r - rover ?s - liquid)
    (saved_data ?r - rover ?s - liquid)
    (data_sent ?s - liquid)
  )

  (:functions
    (energy ?r - rover)
    (max_energy ?r - rover)
    (move_cost ?from ?to - waypoint)       ; energy cost of the edge (weighted graph)

    (rock_load ?r - rover)                 ; number of rocks currently in the bay
    (rock_capacity ?r - rover)

    (tank_level ?r - rover)                ; litres currently in the tank
    (tank_capacity ?r - rover)
    (volume ?s - liquid)                   ; litres of a liquid sample

    (energy_spent)                         ; cumulative energy spent (minimized by :metric)
  )

  ; energy costs: move = edge weight, scan 1, collect 2, analyze 3, deliver 5, transmit 6

  (:action move
    :parameters (?r - rover ?from ?to - waypoint)
    :precondition (and
      (at ?r ?from)
      (connected ?from ?to)
      (>= (energy ?r) (move_cost ?from ?to))
    )
    :effect (and
      (not (at ?r ?from))
      (at ?r ?to)
      (decrease (energy ?r) (move_cost ?from ?to))
      (increase (energy_spent) (move_cost ?from ?to))
    )
  )

  (:action scan_sample
    :parameters (?r - rover ?s - sample ?w - waypoint)
    :precondition (and
      (at ?r ?w)
      (sample_at ?s ?w)
      (not (scanned ?s))
      (not (analyzed ?s))
      (>= (energy ?r) 1)
    )
    :effect (and
      (scanned ?s)
      (decrease (energy ?r) 1)
      (increase (energy_spent) 1)
    )
  )

  (:action collect_rock
    :parameters (?r - rover ?s - rock ?w - waypoint)
    :precondition (and
      (at ?r ?w)
      (sample_at ?s ?w)
      (scanned ?s)
      (< (rock_load ?r) (rock_capacity ?r))
      (>= (energy ?r) 2)
    )
    :effect (and
      (not (sample_at ?s ?w))
      (carrying_rock ?r ?s)
      (increase (rock_load ?r) 1)
      (decrease (energy ?r) 2)
      (increase (energy_spent) 2)
    )
  )

  (:action deliver_rock
    :parameters (?r - rover ?s - rock)
    :precondition (and
      (at ?r base)
      (carrying_rock ?r ?s)
      (>= (energy ?r) 5)
    )
    :effect (and
      (not (carrying_rock ?r ?s))
      (analyzed ?s)
      (decrease (rock_load ?r) 1)
      (decrease (energy ?r) 5)
      (increase (energy_spent) 5)
    )
  )

  (:action collect_liquid
    :parameters (?r - rover ?s - liquid ?w - waypoint)
    :precondition (and
      (at ?r ?w)
      (sample_at ?s ?w)
      (scanned ?s)
      (<= (+ (tank_level ?r) (volume ?s)) (tank_capacity ?r))
      (>= (energy ?r) 2)
    )
    :effect (and
      (not (sample_at ?s ?w))
      (in_tank ?r ?s)
      (increase (tank_level ?r) (volume ?s))
      (decrease (energy ?r) 2)
      (increase (energy_spent) 2)
    )
  )

  ; on-board lab: saves data and immediately flushes volume(?s) from the tank
  (:action analyze_liquid
    :parameters (?r - rover ?s - liquid)
    :precondition (and
      (in_tank ?r ?s)
      (>= (energy ?r) 3)
    )
    :effect (and
      (not (in_tank ?r ?s))
      (saved_data ?r ?s)
      (analyzed ?s)
      (decrease (tank_level ?r) (volume ?s))
      (decrease (energy ?r) 3)
      (increase (energy_spent) 3)
    )
  )

  (:action transmit_data
    :parameters (?r - rover ?s - liquid ?w - waypoint)
    :precondition (and
      (at ?r ?w)
      (radio_coverage ?w)
      (saved_data ?r ?s)
      (>= (energy ?r) 6)
    )
    :effect (and
      (not (saved_data ?r ?s))
      (data_sent ?s)
      (decrease (energy ?r) 6)
      (increase (energy_spent) 6)
    )
  )

  ; full recharge, only at a charging station
  (:action recharge
    :parameters (?r - rover ?w - waypoint)
    :precondition (and
      (at ?r ?w)
      (charging_station ?w)
      (< (energy ?r) (max_energy ?r))
    )
    :effect (assign (energy ?r) (max_energy ?r))
  )
)
