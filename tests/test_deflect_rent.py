"""Deflect Rent: the payer names another seat (not the owner); that seat pays the same rent to the
owner, and the payer pays nothing. The card is used up.

Aria's open point, settled the way she suggested: if the named seat holds a rent card of its own,
a second window opens for them, and the rent stays waiting until that window is answered.
"""

from pathlib import Path

import pytest

from engine.deeds import Deed, DeedTable
from engine.event_log import EventLog
from engine.game import Game, GameError
from engine.wait import Table
from engine.windows import load_held_cards

CARDS = load_held_cards(Path(__file__).resolve().parent.parent / "data" / "held_cards.json")


def _setup(tmp_path, aether=(), andrew=()):
    deeds = DeedTable()
    deeds.add_deed(Deed("one", "g", price=60, rents=[40, 20, 60, 180, 320, 450, 600]))
    deeds.place("one", ("middle", 20))
    log = EventLog.create(tmp_path / "g.jsonl", rules_version="faithful-1")
    game = Game(
        log=log, deeds=deeds, seats=["aether", "aria", "andrew"], starting_cash=1500,
        table=Table(log), hands={"aether": list(aether), "aria": [], "andrew": list(andrew)},
        cards=CARDS,
    )
    game.buy("aria", ("middle", 20))
    return game


def _play(game, seat):
    ask = game.table.asks_for(seat)[0]
    game.table.answer(seat, ask["id"], play=True)


def test_the_named_seat_pays_the_owner_and_the_payer_pays_nothing(tmp_path):
    game = _setup(tmp_path, aether=["ch_deflect_rent"])
    game.pay_rent("aether", ("middle", 20))
    _play(game, "aether")
    assert game.settle_rent(target="andrew") == "deflected"
    assert game.cash["aether"] == 1500
    assert game.cash["andrew"] == 1460
    assert game.cash["aria"] == 1440 + 40
    assert game.hands["aether"] == []


def test_the_card_needs_a_target(tmp_path):
    game = _setup(tmp_path, aether=["ch_deflect_rent"])
    game.pay_rent("aether", ("middle", 20))
    _play(game, "aether")
    with pytest.raises(GameError):
        game.settle_rent()
    assert game.cash["aether"] == 1500 and game.cash["andrew"] == 1500


def test_the_owner_cannot_be_the_target(tmp_path):
    game = _setup(tmp_path, aether=["ch_deflect_rent"])
    game.pay_rent("aether", ("middle", 20))
    _play(game, "aether")
    with pytest.raises(GameError):
        game.settle_rent(target="aria")


def test_the_payer_cannot_target_themself(tmp_path):
    game = _setup(tmp_path, aether=["ch_deflect_rent"])
    game.pay_rent("aether", ("middle", 20))
    _play(game, "aether")
    with pytest.raises(GameError):
        game.settle_rent(target="aether")


def test_a_named_seat_holding_a_rent_card_gets_its_own_window_and_the_rent_waits(tmp_path):
    game = _setup(tmp_path, aether=["ch_deflect_rent"], andrew=["sh_rent_dodge"])
    game.pay_rent("aether", ("middle", 20))
    _play(game, "aether")
    assert game.settle_rent(target="andrew") == "waiting"
    assert [a["card"] for a in game.table.asks_for("andrew")] == ["sh_rent_dodge"]
    assert game.cash["andrew"] == 1500


def test_the_named_seat_passing_then_pays(tmp_path):
    game = _setup(tmp_path, aether=["ch_deflect_rent"], andrew=["sh_rent_dodge"])
    game.pay_rent("aether", ("middle", 20))
    _play(game, "aether")
    game.settle_rent(target="andrew")
    ask = game.table.asks_for("andrew")[0]
    game.table.answer("andrew", ask["id"], play=False)
    assert game.settle_rent() == "deflected"
    assert game.cash["andrew"] == 1460 and game.cash["aria"] == 1480


def test_the_named_seat_dodging_means_nobody_pays(tmp_path):
    game = _setup(tmp_path, aether=["ch_deflect_rent"], andrew=["sh_rent_dodge"])
    game.pay_rent("aether", ("middle", 20))
    _play(game, "aether")
    game.settle_rent(target="andrew")
    _play(game, "andrew")
    assert game.settle_rent() == "avoided"
    assert game.cash["andrew"] == 1500 and game.cash["aria"] == 1440


def test_a_game_rebuilt_from_its_log_has_the_same_cash(tmp_path):
    game = _setup(tmp_path, aether=["ch_deflect_rent"])
    game.pay_rent("aether", ("middle", 20))
    _play(game, "aether")
    game.settle_rent(target="andrew")
    deeds = DeedTable()
    deeds.add_deed(Deed("one", "g", price=60, rents=[40, 20, 60, 180, 320, 450, 600]))
    deeds.place("one", ("middle", 20))
    replayed = Game.replay(EventLog.open(tmp_path / "g.jsonl"), deeds=deeds)
    assert replayed.cash == game.cash
