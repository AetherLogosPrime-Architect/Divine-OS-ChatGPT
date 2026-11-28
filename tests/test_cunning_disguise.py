"""Cunning Disguise ("Steal the rent due and collect it yourself"): the payer pays nothing, the owner
gets nothing, and the payer collects the rent from the Bank. The mirror of Check Fraud.

Marked CHECK: the card picture's text was cut at the edge, so this reading of the wording stands
until Dad or another copy of the card confirms it. The test names that on purpose.
"""

from pathlib import Path

from engine.deeds import Deed, DeedTable
from engine.event_log import EventLog
from engine.game import Game
from engine.wait import Table
from engine.windows import load_held_cards

CARDS = load_held_cards(Path(__file__).resolve().parent.parent / "data" / "held_cards.json")


def _deeds():
    deeds = DeedTable()
    deeds.add_deed(Deed("one", "g", price=60, rents=[40, 20, 60, 180, 320, 450, 600]))
    deeds.place("one", ("middle", 20))
    return deeds


def _played(tmp_path):
    log = EventLog.create(tmp_path / "g.jsonl", rules_version="faithful-1")
    game = Game(
        log=log, deeds=_deeds(), seats=["aether", "aria", "andrew"], starting_cash=1500,
        table=Table(log), hands={"aether": ["ch_cunning_disguise"], "aria": [], "andrew": []},
        cards=CARDS,
    )
    game.buy("aria", ("middle", 20))
    game.pay_rent("aether", ("middle", 20))
    ask = game.table.asks_for("aether")[0]
    game.table.answer("aether", ask["id"], play=True)
    return game


def test_the_payer_collects_the_rent_from_the_bank_and_the_owner_gets_nothing(tmp_path):
    game = _played(tmp_path)
    assert game.settle_rent() == "stolen"
    assert game.cash["aether"] == 1540
    assert game.cash["aria"] == 1440
    assert game.bank_paid == 40
    assert game.hands["aether"] == []


def test_the_books_balance_when_the_bank_pays_the_payer(tmp_path):
    game = _played(tmp_path)
    game.settle_rent()
    deed_value = sum(d.price for d in game.deeds.deeds.values() if d.owner)
    assert sum(game.cash.values()) + deed_value - game.bank_paid == 1500 * 3


def test_a_game_rebuilt_from_its_log_has_the_same_cash(tmp_path):
    game = _played(tmp_path)
    game.settle_rent()
    replayed = Game.replay(EventLog.open(tmp_path / "g.jsonl"), deeds=_deeds())
    assert replayed.cash == game.cash and replayed.bank_paid == game.bank_paid
