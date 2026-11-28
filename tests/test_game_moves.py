"""A seat rolls two dice, moves over the board, and lands. Faithful first: two normal dice only.

Not here yet, named plainly: the speed die, doubles and their jail rule, Mr. Monopoly and bus
bonus moves, pay corners, London Bridge and the tunnel (the board's lane crossings are in). The
roll is an event; the move is an event; a replay applies both and rolls nothing.
"""

from engine.deeds import Deed, DeedTable
from engine.event_log import EventLog
from engine.game import Game
from engine.main_board import main_board
from engine.movement import Position


def _dice(*values):
    return iter(values).__next__


def _table():
    table = DeedTable()
    table.add_deed(Deed("one", "g", price=60, rents=[4, 20, 60, 180, 320, 450, 600]))
    table.place("one", ("middle", 20))
    return table


def _game(tmp_path):
    log = EventLog.create(tmp_path / "g.jsonl", rules_version="faithful-1")
    return Game(
        log=log,
        deeds=_table(),
        seats=["aether", "aria"],
        starting_cash=1500,
        board=main_board(),
        start=("middle", 15),
    )


def test_every_seat_starts_on_the_start_square(tmp_path):
    game = _game(tmp_path)
    assert game.positions["aether"] == Position("main", "middle", 15)
    assert game.positions["aria"] == Position("main", "middle", 15)


def test_a_move_rolls_two_dice_as_an_event_and_moves_by_their_sum(tmp_path):
    game = _game(tmp_path)
    game.move_seat("aether", rng=_dice(2, 3), choose_lane=None)  # odd 5: stays on the lane
    assert game.positions["aether"] == Position("main", "middle", 20)
    types = [e["type"] for e in game.log.events()]
    assert types[-2:] == ["DICE_ROLLED", "MOVED"]


def test_the_move_event_carries_where_from_where_to_and_the_roll(tmp_path):
    game = _game(tmp_path)
    game.move_seat("aether", rng=_dice(2, 3), choose_lane=None)
    moved = list(game.log.events())[-1]
    assert moved["seat"] == "aether"
    assert moved["from"] == ["middle", 15] and moved["to"] == ["middle", 20]
    assert moved["roll"] == [2, 3]


def test_an_even_roll_that_passes_a_crossing_switches_lanes_and_asks_the_seat_which(tmp_path):
    game = _game(tmp_path)
    asked = []

    def choose(options):
        asked.append(tuple(options))
        return "third"

    game.move_seat("aether", rng=_dice(2, 4), choose_lane=choose)  # 6, the book's example
    assert game.positions["aether"] == Position("main", "third", 15)
    assert asked == [("outer", "third")]


def test_the_lane_choice_is_logged_inside_the_move_events(tmp_path):
    game = _game(tmp_path)
    game.move_seat("aether", rng=_dice(2, 4), choose_lane=lambda options: "third")
    kinds = [e["type"] for e in game.log.events()]
    assert "LANE_CHOSEN" in kinds and "LANE_SWITCHED" in kinds


def test_landing_reports_the_square_and_the_deed_on_it(tmp_path):
    game = _game(tmp_path)
    landing = game.move_seat("aether", rng=_dice(2, 3), choose_lane=None)
    assert landing.square == ("middle", 20)
    assert landing.deed.name == "one"


def test_landing_on_a_square_with_no_deed_reports_none(tmp_path):
    game = _game(tmp_path)
    landing = game.move_seat("aether", rng=_dice(1, 1), choose_lane=None)
    assert landing.square == ("middle", 17)
    assert landing.deed is None


def test_a_game_rebuilt_from_its_log_has_every_seat_where_it_was(tmp_path):
    game = _game(tmp_path)
    game.move_seat("aether", rng=_dice(2, 4), choose_lane=lambda options: "third")
    game.move_seat("aria", rng=_dice(2, 3), choose_lane=None)
    replayed = Game.replay(
        EventLog.open(tmp_path / "g.jsonl"), deeds=_table(), board=main_board()
    )
    assert replayed.positions == game.positions


def test_a_replay_does_not_roll_again(tmp_path):
    game = _game(tmp_path)
    game.move_seat("aether", rng=_dice(2, 3), choose_lane=None)
    count = len(list(game.log.events()))
    Game.replay(EventLog.open(tmp_path / "g.jsonl"), deeds=_table(), board=main_board())
    assert len(list(EventLog.open(tmp_path / "g.jsonl").events())) == count
