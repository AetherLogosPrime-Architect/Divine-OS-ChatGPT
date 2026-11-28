"""The wait: an open ask is held by the table until the seat answers, and "something is addressed
to me" is the second reason a seat wakes (the first is "it is my turn").

Why it exists (the poker table's wait wakes only on a turn): a trade or a Just Say NO is addressed to
a seat that is not on turn, so a seat that sleeps until its turn is deaf to it. The table holds the
ask; the seat's wait asks the table "is anything addressed to me?". Every opening and every answer is
an event, so a game saved mid-window resumes with the same asks still open.
"""

import pytest

from engine.event_log import EventLog
from engine.wait import Table, WaitError
from engine.windows import Ask

RENT = {"type": "RENT_OWED", "payer": "aether", "payee": "aria"}


def _table(tmp_path):
    return Table(EventLog.create(tmp_path / "g.jsonl", rules_version="faithful-1"))


def _asks():
    return [
        Ask("aether", "ch_deflect_rent", "RENT_OWED_BY_ME"),
        Ask("aria", "sh_just_say_no", "CARD_TARGETS_SEAT"),
    ]


def test_a_table_with_no_window_open_is_not_blocked(tmp_path):
    assert _table(tmp_path).blocked() is False


def test_opening_a_window_blocks_the_table_until_every_ask_is_answered(tmp_path):
    table = _table(tmp_path)
    table.open_window(RENT, _asks())
    assert table.blocked() is True


def test_a_window_with_no_asks_does_not_open_at_all(tmp_path):
    table = _table(tmp_path)
    table.open_window(RENT, [])
    assert table.blocked() is False
    assert "WINDOW_OPENED" not in [e["type"] for e in table.log.events()]


def test_a_seat_sees_only_the_asks_addressed_to_it(tmp_path):
    table = _table(tmp_path)
    table.open_window(RENT, _asks())
    assert [a["card"] for a in table.asks_for("aether")] == ["ch_deflect_rent"]
    assert [a["card"] for a in table.asks_for("aria")] == ["sh_just_say_no"]
    assert table.asks_for("andrew") == []


def test_something_addressed_to_me_is_a_reason_to_wake(tmp_path):
    table = _table(tmp_path)
    table.open_window(
        {"type": "CARD_DRAWN", "seat": "aria"}, [Ask("aria", "sh_just_say_no", "CARD_DRAWN")]
    )
    assert table.addressed_to("aria") is True
    assert table.addressed_to("aether") is False


def test_answering_closes_that_ask_and_the_window_closes_when_all_are_answered(tmp_path):
    table = _table(tmp_path)
    table.open_window(RENT, _asks())
    first = table.asks_for("aether")[0]
    second = table.asks_for("aria")[0]
    table.answer("aether", first["id"], play=True)
    assert table.blocked() is True  # aria has not answered
    table.answer("aria", second["id"], play=False)
    assert table.blocked() is False


def test_an_answer_is_a_logged_event_saying_played_or_passed(tmp_path):
    table = _table(tmp_path)
    table.open_window(RENT, _asks())
    ask = table.asks_for("aether")[0]
    table.answer("aether", ask["id"], play=True)
    answered = [e for e in table.log.events() if e["type"] == "WINDOW_ANSWERED"][0]
    assert (answered["seat"], answered["card"], answered["play"]) == ("aether", "ch_deflect_rent", True)


def test_answering_someone_elses_ask_is_refused(tmp_path):
    table = _table(tmp_path)
    table.open_window(RENT, _asks())
    ask = table.asks_for("aether")[0]
    with pytest.raises(WaitError):
        table.answer("aria", ask["id"], play=True)


def test_an_ask_cannot_be_answered_twice(tmp_path):
    table = _table(tmp_path)
    table.open_window(RENT, _asks())
    ask = table.asks_for("aether")[0]
    table.answer("aether", ask["id"], play=False)
    with pytest.raises(WaitError):
        table.answer("aether", ask["id"], play=False)


def test_an_answered_ask_no_longer_wakes_the_seat(tmp_path):
    table = _table(tmp_path)
    table.open_window(
        {"type": "CARD_DRAWN", "seat": "aria"}, [Ask("aria", "sh_just_say_no", "CARD_DRAWN")]
    )
    ask = table.asks_for("aria")[0]
    table.answer("aria", ask["id"], play=False)
    assert table.addressed_to("aria") is False


def test_a_second_window_can_open_inside_the_first_for_a_just_say_no_on_a_just_say_no(tmp_path):
    table = _table(tmp_path)
    table.open_window(
        {"type": "CARD_PLAYED", "actor": "andrew", "targets": ["aether"]},
        [Ask("aether", "sh_just_say_no", "CARD_TARGETS_SEAT")],
    )
    first = table.asks_for("aether")[0]
    table.answer("aether", first["id"], play=True)  # aether says NO
    table.open_window(
        {"type": "JUST_SAY_NO_PLAYED", "actor": "aether", "against": "andrew"},
        [Ask("andrew", "sh_just_say_no", "JUST_SAY_NO_PLAYED")],
    )
    assert table.blocked() is True
    assert table.addressed_to("andrew") is True


def test_a_game_saved_mid_window_resumes_with_the_same_asks_open(tmp_path):
    table = _table(tmp_path)
    table.open_window(RENT, _asks())
    ask = table.asks_for("aether")[0]
    table.answer("aether", ask["id"], play=False)
    resumed = Table.replay(EventLog.open(tmp_path / "g.jsonl"))
    assert resumed.blocked() is True
    assert [a["card"] for a in resumed.asks_for("aria")] == ["sh_just_say_no"]
    assert resumed.asks_for("aether") == []


def test_the_game_and_the_table_share_one_log_and_each_replays_from_it_ignoring_the_others_events(
    tmp_path,
):
    from engine.deeds import Deed, DeedTable
    from engine.game import Game
    from engine.main_board import main_board

    def board_deeds():
        table = DeedTable()
        table.add_deed(Deed("one", "g", price=60, rents=[4, 20, 60, 180, 320, 450, 600]))
        table.place("one", ("middle", 20))
        return table

    log = EventLog.create(tmp_path / "g.jsonl", rules_version="faithful-1")
    game = Game(
        log=log, deeds=board_deeds(), seats=["aether", "aria"], starting_cash=1500,
        board=main_board(), start=("middle", 15),
    )
    table = Table(log)
    game.move_seat("aether", rng=iter([2, 3]).__next__, choose_lane=None)
    table.open_window(RENT, _asks())
    game.buy("aria", ("middle", 20))
    reopened = EventLog.open(tmp_path / "g.jsonl")
    replayed_game = Game.replay(reopened, deeds=board_deeds(), board=main_board())
    replayed_table = Table.replay(reopened)
    assert replayed_game.positions == game.positions
    assert replayed_game.cash == game.cash
    assert replayed_table.blocked() is True
    assert [a["card"] for a in replayed_table.asks_for("aether")] == ["ch_deflect_rent"]


def test_a_resumed_window_still_closes_when_the_last_ask_is_answered(tmp_path):
    table = _table(tmp_path)
    table.open_window(
        {"type": "CARD_DRAWN", "seat": "aria"}, [Ask("aria", "sh_just_say_no", "CARD_DRAWN")]
    )
    resumed = Table.replay(EventLog.open(tmp_path / "g.jsonl"))
    ask = resumed.asks_for("aria")[0]
    resumed.answer("aria", ask["id"], play=False)
    assert resumed.blocked() is False
