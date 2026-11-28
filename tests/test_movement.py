"""Movement over a lane graph. Faithful to the mod first (Aria's reading of the book).

Fixture mirrors the rulebook's one worked example: from States Avenue, a roll of
six passes Maryland, Virginia, the Pennsylvania Railroad station, Fifth Avenue,
Shenanigans and lands on Madison Avenue, on the next lane in.
"""

import pytest

from engine.movement import Board, Lane, Position, move

# Outer lane (clockwise indexes 0..11) and inner lane (0..7).
# Outer: 0 States 1 Maryland 2 Virginia 3 PennRR(station) 4 filler 5 filler ...
# The station links to inner index 0; inner 1 Fifth, 2 Shenanigans, 3 Madison.
# NOTE: the example counts Fifth, Shenanigans, Madison AFTER the station on the
# new lane, so landing on Madison = station(1 step) + 3 more.


def board():
    outer = Lane("outer", 12)
    inner = Lane("inner", 8)
    return Board(
        lanes={"outer": outer, "inner": inner},
        crossings={
            ("outer", 3): {"inner": 0},
            ("inner", 0): {"outer": 3},
        },
        neighbours={"outer": ["inner"], "inner": ["outer"]},
    )


def at(lane, index, direction=1, parked=False):
    return Position("main", lane, index, direction, parked)


def test_rulebook_example_even_roll_rides_the_station_onto_the_next_lane():
    # Six steps from States (outer 0): Maryland, Virginia, station, then 3 on inner.
    result = move(board(), at("outer", 0), steps=6, roll_total=6, choose_lane=None)
    assert (result.position.lane, result.position.index) == ("inner", 3)


def test_odd_roll_stays_on_the_lane():
    result = move(board(), at("outer", 0), steps=5, roll_total=5, choose_lane=None)
    assert (result.position.lane, result.position.index) == ("outer", 5)


def test_a_roll_that_does_not_reach_the_station_is_unchanged_by_parity():
    result = move(board(), at("outer", 0), steps=2, roll_total=2, choose_lane=None)
    assert (result.position.lane, result.position.index) == ("outer", 2)


def test_landing_exactly_on_a_station_parks_you_there():
    result = move(board(), at("outer", 0), steps=3, roll_total=3, choose_lane=None)
    assert (result.position.lane, result.position.index) == ("outer", 3)
    assert result.position.parked is True


def test_next_roll_from_a_parked_station_even_switches_before_moving():
    start = at("outer", 3, parked=True)
    result = move(board(), start, steps=2, roll_total=2, choose_lane=None)
    # switch to inner 0 for free, then two steps: inner 2
    assert (result.position.lane, result.position.index) == ("inner", 2)
    assert result.position.parked is False


def test_next_roll_from_a_parked_station_odd_stays():
    start = at("outer", 3, parked=True)
    result = move(board(), start, steps=3, roll_total=3, choose_lane=None)
    assert (result.position.lane, result.position.index) == ("outer", 6)


def test_lanes_wrap_around():
    result = move(board(), at("outer", 10), steps=4, roll_total=4, choose_lane=None)
    assert (result.position.lane, result.position.index) == ("outer", 2)


def test_two_neighbours_ask_the_seat_which_and_the_log_records_the_choice():
    b = Board(
        lanes={"a": Lane("a", 6), "b": Lane("b", 6), "c": Lane("c", 6)},
        crossings={("b", 1): {"a": 0, "c": 0}},
        neighbours={"a": ["b"], "b": ["a", "c"], "c": ["b"]},
    )
    asked = []

    def chooser(options):
        asked.append(tuple(options))
        return "c"

    result = move(b, at("b", 0), steps=4, roll_total=4, choose_lane=chooser)
    assert asked == [("a", "c")]
    assert result.position.lane == "c"
    assert [e["type"] for e in result.events if e["type"] == "LANE_CHOSEN"] == ["LANE_CHOSEN"]


def test_two_neighbours_without_a_chooser_fails_loud():
    b = Board(
        lanes={"a": Lane("a", 6), "b": Lane("b", 6), "c": Lane("c", 6)},
        crossings={("b", 1): {"a": 0, "c": 0}},
        neighbours={"a": ["b"], "b": ["a", "c"], "c": ["b"]},
    )
    with pytest.raises(ValueError):
        move(b, at("b", 0), steps=4, roll_total=4, choose_lane=None)


def test_direction_backward_walks_the_other_way():
    result = move(board(), at("outer", 5, direction=-1), steps=2, roll_total=2, choose_lane=None)
    assert (result.position.lane, result.position.index) == ("outer", 3)
    assert result.position.parked is True


def test_events_record_every_step_and_the_switch():
    result = move(board(), at("outer", 0), steps=6, roll_total=6, choose_lane=None)
    types = [e["type"] for e in result.events]
    assert "LANE_SWITCHED" in types
    assert types.count("STEPPED") >= 5
