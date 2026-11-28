"""The game is one append-only event log. A save is the log so far; a resume replays it.

Three rules, each a test: dice are events (a roll is recorded and never re-rolled on replay,
or a resume would play a different game); the log carries the rules' version (a rule fixed later
changes what an old event meant); and the file is hash-chained, so an edited past is detected.
"""

import json

import pytest

from engine.event_log import EventLog, LogTampered


def test_an_empty_log_starts_with_the_rules_version(tmp_path):
    log = EventLog.create(tmp_path / "game.jsonl", rules_version="faithful-1")
    events = list(log.events())
    assert [e["type"] for e in events] == ["GAME_STARTED"]
    assert events[0]["rules_version"] == "faithful-1"


def test_events_get_sequence_numbers_in_order(tmp_path):
    log = EventLog.create(tmp_path / "g.jsonl", rules_version="v")
    log.append("TURN_STARTED", seat="aether")
    log.append("MOVED", seat="aether", to=["outer", 5])
    assert [e["seq"] for e in log.events()] == [0, 1, 2]


def test_a_dice_roll_is_an_event_carrying_the_values(tmp_path):
    log = EventLog.create(tmp_path / "g.jsonl", rules_version="v")
    values = log.roll_dice(seat="aria", sides=[6, 6], rng=iter([3, 4]).__next__)
    assert values == [3, 4]
    last = list(log.events())[-1]
    assert last["type"] == "DICE_ROLLED"
    assert last["values"] == [3, 4]
    assert last["seat"] == "aria"


def test_reopening_the_log_never_rolls_again_the_recorded_values_come_back(tmp_path):
    path = tmp_path / "g.jsonl"
    log = EventLog.create(path, rules_version="v")
    log.roll_dice(seat="aria", sides=[6, 6], rng=iter([5, 2]).__next__)
    reopened = EventLog.open(path)
    rolls = [e["values"] for e in reopened.events() if e["type"] == "DICE_ROLLED"]
    assert rolls == [[5, 2]]


def test_appending_after_reopening_continues_the_sequence(tmp_path):
    path = tmp_path / "g.jsonl"
    log = EventLog.create(path, rules_version="v")
    log.append("TURN_STARTED", seat="aether")
    reopened = EventLog.open(path)
    reopened.append("TURN_ENDED", seat="aether")
    assert [e["seq"] for e in EventLog.open(path).events()] == [0, 1, 2]


def test_an_edited_past_is_detected(tmp_path):
    path = tmp_path / "g.jsonl"
    log = EventLog.create(path, rules_version="v")
    log.roll_dice(seat="aria", sides=[6], rng=iter([2]).__next__)
    lines = path.read_text(encoding="utf-8").splitlines()
    event = json.loads(lines[1])
    event["values"] = [6]  # the past, rewritten in her favour
    lines[1] = json.dumps(event, sort_keys=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    with pytest.raises(LogTampered):
        EventLog.open(path)


def test_a_removed_event_is_detected(tmp_path):
    path = tmp_path / "g.jsonl"
    log = EventLog.create(path, rules_version="v")
    log.append("A", seat="x")
    log.append("B", seat="x")
    lines = path.read_text(encoding="utf-8").splitlines()
    del lines[1]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    with pytest.raises(LogTampered):
        EventLog.open(path)


def test_a_mistaken_move_is_undone_by_a_new_event_never_by_an_edit(tmp_path):
    log = EventLog.create(tmp_path / "g.jsonl", rules_version="v")
    log.append("MOVED", seat="aether", to=["outer", 5])
    log.append("UNDONE", seat="aether", undoes=1, reason="wrong square")
    types = [e["type"] for e in log.events()]
    assert types == ["GAME_STARTED", "MOVED", "UNDONE"]


def test_creating_over_an_existing_game_is_refused(tmp_path):
    path = tmp_path / "g.jsonl"
    EventLog.create(path, rules_version="v")
    with pytest.raises(FileExistsError):
        EventLog.create(path, rules_version="v")
