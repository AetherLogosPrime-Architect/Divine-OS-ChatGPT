"""A whole turn, in the order the rulebook's Movement Order section gives.

Roll two regular dice and the speed die (faces: 1, 2, 3, Mr. Monopoly twice, Bus). If the speed die
shows pips, move the total of all three; if it shows Mr. Monopoly or the Bus, move by the two
regular dice and a bonus move follows (named PENDING here: bonus moves are not built, so they are
recorded and never faked). Doubles (the two regular dice) roll again; the third doubles in a row
sends you to Jail instead of moving; going to Jail ends the turn. A triple of 1, 2 or 3 (the speed
die pips equal both regular dice) lets you move directly to any space and ends the roll.

The test dice are numbers 1 to 6 for each die in order: white, white, speed, where the speed die
roll maps 1, 2, 3 to those pips, 4 and 5 to Mr. Monopoly and 6 to the Bus. Most tests start well
before any lane crossing (the middle lane's spine is at 18, and every doubles total is even, which
switches lanes at a crossing), and one test crosses on purpose.
"""

import pytest

from engine.deeds import Deed, DeedTable
from engine.event_log import EventLog
from engine.game import Game, GameError
from engine.main_board import main_board
from engine.movement import Position


def _dice(*values):
    return iter(values).__next__


def _table():
    table = DeedTable()
    table.add_deed(Deed("one", "g", price=60, rents=[4, 20, 60, 180, 320, 450, 600]))
    table.place("one", ("middle", 15))
    return table


def _game(tmp_path, start=("middle", 8)):
    log = EventLog.create(tmp_path / "g.jsonl", rules_version="faithful-1")
    return Game(
        log=log,
        deeds=_table(),
        seats=["aether", "aria"],
        starting_cash=1500,
        board=main_board(),
        start=start,
    )


def _turn(game, seat, rng, **kw):
    kw.setdefault("choose_lane", lambda options: sorted(options)[-1])
    kw.setdefault("buy_decision", lambda deed: False)
    kw.setdefault("triple_destination", lambda: ("outer", 0))
    return game.take_turn(seat, rng=rng, **kw)


def test_pips_on_all_three_dice_move_the_total_of_all_three(tmp_path):
    game = _game(tmp_path)
    _turn(game, "aether", _dice(1, 2, 3))  # 1 + 2 + 3 pips = 6, from 8 to 14
    assert game.positions["aether"] == Position("main", "middle", 14)


def test_the_book_example_crossing_still_works_inside_a_whole_turn(tmp_path):
    game = _game(tmp_path, start=("middle", 15))
    _turn(game, "aether", _dice(1, 2, 3))  # 6 from 15: passes the spine at 18, the seat picks third
    assert game.positions["aether"] == Position("main", "third", 15)


def test_the_speed_die_is_a_logged_event_with_its_face(tmp_path):
    game = _game(tmp_path)
    _turn(game, "aether", _dice(1, 2, 3))
    speed = [e for e in game.log.events() if e["type"] == "DICE_ROLLED" and e.get("die") == "speed"]
    assert speed and speed[0]["face"] == "3"


def test_a_mr_monopoly_roll_moves_by_the_two_regular_dice_and_records_a_pending_bonus(tmp_path):
    game = _game(tmp_path)
    result = _turn(game, "aether", _dice(2, 3, 4))  # white 2 and 3, speed 4 = Mr. Monopoly
    assert game.positions["aether"] == Position("main", "middle", 13)  # moved 5, no extra pip
    assert result.bonus_pending == ["MR_MONOPOLY"]
    assert "BONUS_PENDING" in [e["type"] for e in game.log.events()]


def test_a_bus_roll_records_a_pending_bus_bonus(tmp_path):
    game = _game(tmp_path)
    result = _turn(game, "aether", _dice(2, 3, 6))
    assert result.bonus_pending == ["BUS"]


def test_doubles_roll_again_and_the_turn_collects_both_moves(tmp_path):
    game = _game(tmp_path)
    # doubles 2-2 with Mr. Monopoly (move 4), then 1-2 with Mr. Monopoly (move 3)
    result = _turn(game, "aether", _dice(2, 2, 4, 1, 2, 5))
    assert len(result.rolls) == 2
    assert game.positions["aether"].index == 8 + 4 + 3


def test_three_doubles_in_a_row_send_you_to_jail_and_you_do_not_move_on_the_third(tmp_path):
    game = _game(tmp_path)
    result = _turn(game, "aether", _dice(1, 1, 4, 2, 2, 4, 3, 3, 4))
    assert result.went_to_jail is True
    assert game.in_jail["aether"] is True
    assert game.positions["aether"].index == 8 + 2 + 4  # only the first two doubles moved
    assert "SENT_TO_JAIL" in [e["type"] for e in game.log.events()]


def test_going_to_jail_ends_the_turn_even_with_doubles(tmp_path):
    game = _game(tmp_path)
    result = _turn(game, "aether", _dice(1, 1, 4, 2, 2, 4, 3, 3, 4, 9, 9, 9))
    assert len(result.rolls) == 3  # the extra dice were never rolled


def test_a_triple_of_one_two_or_three_moves_you_directly_to_any_space_and_ends_the_roll(tmp_path):
    game = _game(tmp_path)
    result = _turn(game, "aether", _dice(2, 2, 2), triple_destination=lambda: ("core", 5))
    assert game.positions["aether"] == Position("main", "core", 5)
    assert len(result.rolls) == 1  # the doubles rolled with it do not roll again


def test_a_triple_does_not_send_you_to_jail_after_two_doubles(tmp_path):
    game = _game(tmp_path)
    # doubles 1-1 and 2-2 (speed Mr. Monopoly), then a triple of threes on the third roll
    result = _turn(
        game, "aether", _dice(1, 1, 4, 2, 2, 4, 3, 3, 3), triple_destination=lambda: ("core", 5)
    )
    assert result.went_to_jail is False
    assert game.positions["aether"] == Position("main", "core", 5)


def test_landing_on_an_unowned_deed_asks_the_seat_to_buy_and_buys_on_yes(tmp_path):
    game = _game(tmp_path)
    _turn(game, "aether", _dice(3, 4, 4), buy_decision=lambda deed: True)  # 7 from 8 lands on 15
    assert game.deeds.deeds["one"].owner == "aether"


def test_a_no_leaves_the_deed_unowned_for_the_auction_that_is_not_built(tmp_path):
    game = _game(tmp_path)
    _turn(game, "aether", _dice(3, 4, 4), buy_decision=lambda deed: False)
    assert game.deeds.deeds["one"].owner is None


def test_landing_on_an_owned_deed_pays_the_rent(tmp_path):
    game = _game(tmp_path)
    game.buy("aria", ("middle", 15))
    _turn(game, "aether", _dice(3, 4, 4))
    assert game.cash["aether"] == 1500 - 4


def test_a_seat_in_jail_cannot_take_a_normal_turn_because_the_jail_board_is_not_built(tmp_path):
    game = _game(tmp_path)
    _turn(game, "aether", _dice(1, 1, 4, 2, 2, 4, 3, 3, 4))
    with pytest.raises(GameError):
        _turn(game, "aether", _dice(1, 2, 3))


def test_every_seat_starts_with_no_jail_visits(tmp_path):
    assert _game(tmp_path).jail_count == {"aether": 0, "aria": 0}


def test_each_trip_to_jail_is_counted_per_seat_because_the_entry_corner_depends_on_it(tmp_path):
    # Aria 2026-11-28: the jail board's entry corner is chosen by how many times a seat has been
    # sent, so the count is carried from the start, not bolted on after a replay exists.
    game = _game(tmp_path)
    _turn(game, "aether", _dice(1, 1, 4, 2, 2, 4, 3, 3, 4))
    assert game.jail_count == {"aether": 1, "aria": 0}


def test_the_jail_event_carries_the_count_so_a_replay_needs_no_guess(tmp_path):
    game = _game(tmp_path)
    _turn(game, "aether", _dice(1, 1, 4, 2, 2, 4, 3, 3, 4))
    jailed = [e for e in game.log.events() if e["type"] == "SENT_TO_JAIL"][0]
    assert jailed["jail_count"] == 1


def test_a_replay_restores_the_jail_count(tmp_path):
    game = _game(tmp_path)
    _turn(game, "aether", _dice(1, 1, 4, 2, 2, 4, 3, 3, 4))
    replayed = Game.replay(EventLog.open(tmp_path / "g.jsonl"), deeds=_table(), board=main_board())
    assert replayed.jail_count == game.jail_count


def test_a_game_with_whole_turns_in_it_replays_to_the_same_positions_and_jail(tmp_path):
    game = _game(tmp_path)
    _turn(game, "aether", _dice(1, 1, 4, 2, 2, 4, 3, 3, 4))  # aether goes to jail
    _turn(game, "aria", _dice(3, 4, 4), buy_decision=lambda deed: True)
    replayed = Game.replay(EventLog.open(tmp_path / "g.jsonl"), deeds=_table(), board=main_board())
    assert replayed.positions == game.positions
    assert replayed.in_jail == game.in_jail
    assert replayed.cash == game.cash
