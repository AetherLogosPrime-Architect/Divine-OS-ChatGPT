"""No seat reads the raw log: each seat, and the host, reads a projection of it.

Dad (2026-11-28): he sees everything of everyone's except the hidden cards, "and same with everyone
else". The log carries card ids, so a projection redacts them. Rules, in the order they were decided:

- WINDOW_OPENED: the addressed seat sees its own asks (with the card). Everyone else, the host
  included, sees only that a window opened about an event. The NUMBER of asks is hidden too, since
  how many seats hold a fitting card is itself a leak.
- WINDOW_ANSWERED: playing a card is public (the card is revealed by being played); passing is seen
  only by the seat that passed, so no one learns who was holding something by who said no.
- Everything else is public.
- The host is a viewer who holds no hand: he sees what any seat that was not addressed sees.
"""

import json

from engine.event_log import EventLog
from engine.views import HOST, project
from engine.wait import Table
from engine.windows import Ask

RENT = {"type": "RENT_OWED", "payer": "aether", "payee": "aria"}


def _log(tmp_path):
    return EventLog.create(tmp_path / "g.jsonl", rules_version="faithful-1")


def _asks():
    return [
        Ask("aether", "ch_deflect_rent", "RENT_OWED_BY_ME"),
        Ask("aria", "sh_just_say_no", "CARD_TARGETS_SEAT"),
    ]


def _types(events):
    return [e["type"] for e in events]


def test_the_addressed_seat_sees_its_own_ask_with_the_card(tmp_path):
    log = _log(tmp_path)
    Table(log).open_window(RENT, _asks())
    opened = [e for e in project(log.events(), "aether") if e["type"] == "WINDOW_OPENED"][0]
    assert [a["card"] for a in opened["asks"]] == ["ch_deflect_rent"]


def test_another_seat_sees_that_a_window_opened_but_none_of_its_asks(tmp_path):
    log = _log(tmp_path)
    Table(log).open_window(RENT, _asks())
    opened = [e for e in project(log.events(), "andrew") if e["type"] == "WINDOW_OPENED"][0]
    assert "asks" not in opened
    assert opened["about"] == RENT


def test_the_host_sees_no_hidden_card_either(tmp_path):
    log = _log(tmp_path)
    Table(log).open_window(RENT, _asks())
    text = json.dumps(list(project(log.events(), HOST)))
    assert "ch_deflect_rent" not in text and "sh_just_say_no" not in text


def test_playing_a_card_is_public_and_shows_the_card(tmp_path):
    log = _log(tmp_path)
    table = Table(log)
    table.open_window(RENT, _asks())
    ask = table.asks_for("aether")[0]
    table.answer("aether", ask["id"], play=True)
    for viewer in ("aria", "andrew", HOST):
        answered = [e for e in project(log.events(), viewer) if e["type"] == "WINDOW_ANSWERED"]
        assert [e["card"] for e in answered] == ["ch_deflect_rent"], viewer


def test_passing_is_seen_only_by_the_seat_that_passed(tmp_path):
    log = _log(tmp_path)
    table = Table(log)
    table.open_window(RENT, _asks())
    ask = table.asks_for("aether")[0]
    table.answer("aether", ask["id"], play=False)
    assert "WINDOW_ANSWERED" in _types(project(log.events(), "aether"))
    for viewer in ("aria", "andrew", HOST):
        assert "WINDOW_ANSWERED" not in _types(project(log.events(), viewer)), viewer


def test_public_events_are_the_same_for_everyone(tmp_path):
    log = _log(tmp_path)
    log.append("MOVED", seat="aether", to=["middle", 20])
    for viewer in ("aether", "aria", HOST):
        assert "MOVED" in _types(project(log.events(), viewer))


def test_the_raw_log_is_not_what_a_projection_returns(tmp_path):
    log = _log(tmp_path)
    Table(log).open_window(RENT, _asks())
    raw = [e for e in log.events() if e["type"] == "WINDOW_OPENED"][0]
    assert "asks" in raw  # the raw log keeps everything; only projections redact
    assert "asks" not in [e for e in project(log.events(), HOST) if e["type"] == "WINDOW_OPENED"][0]


def test_a_projection_never_mutates_the_log(tmp_path):
    log = _log(tmp_path)
    Table(log).open_window(RENT, _asks())
    before = json.dumps(list(log.events()), sort_keys=True)
    list(project(log.events(), HOST))
    assert json.dumps(list(log.events()), sort_keys=True) == before


def test_no_card_id_leaks_to_a_viewer_who_was_never_addressed_in_a_long_random_game(tmp_path):
    import random

    rng = random.Random(5)
    log = _log(tmp_path)
    table = Table(log)
    cards = ["ch_deflect_rent", "sh_just_say_no", "sb_avoid_jail", "ch_fatal_heart_attack"]
    hidden_from_andrew = set()
    for _ in range(40):
        seat = rng.choice(["aether", "aria"])
        card = rng.choice(cards)
        hidden_from_andrew.add(card)
        table.open_window(RENT, [Ask(seat, card, "RENT_OWED_BY_ME")])
        ask = table.asks_for(seat)[0]
        table.answer(seat, ask["id"], play=False)  # always pass, so nothing is ever revealed
    for viewer in ("andrew", HOST):
        text = json.dumps(list(project(log.events(), viewer)))
        assert not any(card in text for card in hidden_from_andrew), viewer
