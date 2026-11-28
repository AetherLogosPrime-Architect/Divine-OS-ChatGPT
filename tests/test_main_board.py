"""The real main board's lanes and bridges, as Aria read them off the picture (2026-11-28).

Index 0 on every lane is its bottom-right corner, counting clockwise. Lane lengths 64, 48, 32, 16.
Bridges are pairs; the loader writes one crossing row per end and refuses a bridge whose end does
not exist. The book's one worked example is the control: from States Avenue a roll of six passes
Maryland, Virginia, the Pennsylvania Railroad station, Fifth Avenue, Shenanigans and lands on
Madison Avenue, which Aria numbers 13, 14, 15 on the third lane after the spine at 12.
"""

import pytest

from engine.board import BoardError, board_from_bridges
from engine.main_board import MAIN_BRIDGES, MAIN_LANES, main_board
from engine.movement import Position, move


def test_the_lane_lengths_are_the_four_aria_counted():
    assert MAIN_LANES == {"outer": 64, "middle": 48, "third": 32, "core": 16}


def test_bridges_are_outer_middle_on_all_four_sides_and_middle_third_on_all_four():
    pairs = {frozenset(b) for b in MAIN_BRIDGES}
    for outer, middle in ((8, 6), (24, 18), (40, 30), (56, 42)):
        assert frozenset({("outer", outer), ("middle", middle)}) in pairs
    for middle, third in ((6, 4), (18, 12), (30, 20), (42, 28)):
        assert frozenset({("middle", middle), ("third", third)}) in pairs


def test_third_core_is_on_three_sides_only_the_bottom_has_none():
    third_core = [b for b in MAIN_BRIDGES if {b[0][0], b[1][0]} == {"third", "core"}]
    assert len(third_core) == 3
    assert not any(("third", 4) in b or ("core", 2) in b for b in third_core)


def test_the_outer_lane_has_one_neighbour_so_no_choice_is_ever_asked():
    board = main_board()
    assert list(board.crossings[("outer", 8)]) == ["middle"]


def test_a_middle_spine_square_joins_both_neighbours_and_the_seat_chooses():
    board = main_board()
    assert sorted(board.crossings[("middle", 18)]) == ["outer", "third"]


def test_the_book_example_lands_on_madison_avenue():
    board = main_board()
    # States Avenue three squares before the middle lane's spine at 18.
    start = Position("main", "middle", 15)
    result = move(board, start, steps=6, roll_total=6, choose_lane=lambda options: "third")
    assert (result.position.lane, result.position.index) == ("third", 15)


def test_an_odd_roll_on_the_same_walk_stays_on_the_middle_lane():
    board = main_board()
    result = move(board, Position("main", "middle", 15), steps=5, roll_total=5, choose_lane=None)
    assert (result.position.lane, result.position.index) == ("middle", 20)


def test_a_bridge_with_a_missing_end_is_refused_not_guessed():
    with pytest.raises(BoardError):
        board_from_bridges({"a": 10, "b": 10}, [(("a", 3), ("c", 3))])


def test_a_bridge_end_past_the_end_of_its_lane_is_refused():
    with pytest.raises(BoardError):
        board_from_bridges({"a": 10, "b": 10}, [(("a", 3), ("b", 10))])


def test_a_bridge_joining_a_lane_to_itself_is_refused():
    with pytest.raises(BoardError):
        board_from_bridges({"a": 10}, [(("a", 3), ("a", 7))])
