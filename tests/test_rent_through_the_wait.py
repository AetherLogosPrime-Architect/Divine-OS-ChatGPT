"""A rent owed goes through the wait: a seat holding a rent card is asked before it pays.

Flow: `pay_rent` computes the rent; if a seat holds a card that could answer it, the table opens a
window and `pay_rent` returns "waiting" and moves no money. The seat answers (play or pass); then
`settle_rent` applies the result: pass means pay as normal, a played card does what the card says.

Card effects built so far, named plainly: RENT DODGE (avoid paying) and Check Fraud (do not pay, the
owner collects the rent from the Bank). Any other rent card that is played is refused loudly as
"not built yet" and moves no money, never silently treated as a pass.
"""

from pathlib import Path

import pytest

from engine.deeds import Deed, DeedTable
from engine.event_log import EventLog
from engine.game import Game, GameError
from engine.wait import Table
from engine.windows import load_held_cards

DATA = Path(__file__).resolve().parent.parent / "data" / "held_cards.json"
CARDS = load_held_cards(DATA)


def _setup(tmp_path, aether_holds=()):
    deeds = DeedTable()
    deeds.add_deed(Deed("one", "g", price=60, rents=[40, 20, 60, 180, 320, 450, 600]))
    deeds.place("one", ("middle", 20))
    log = EventLog.create(tmp_path / "g.jsonl", rules_version="faithful-1")
    hands = {"aether": list(aether_holds), "aria": [], "andrew": []}
    game = Game(
        log=log,
        deeds=deeds,
        seats=["aether", "aria", "andrew"],
        starting_cash=1500,
        table=Table(log),
        hands=hands,
        cards=CARDS,
    )
    game.buy("aria", ("middle", 20))  # aria owns it; rent is 40
    return game


def _answer(game, seat, play):
    ask = game.table.asks_for(seat)[0]
    game.table.answer(seat, ask["id"], play=play)


def test_rent_with_no_card_holders_is_paid_at_once_and_no_window_opens(tmp_path):
    game = _setup(tmp_path)
    assert game.pay_rent("aether", ("middle", 20)) == "paid"
    assert game.cash["aether"] == 1460 and game.cash["aria"] == 1440 + 40
    assert game.table.blocked() is False


def test_a_payer_holding_a_rent_card_is_asked_and_no_money_moves_yet(tmp_path):
    game = _setup(tmp_path, aether_holds=["sh_rent_dodge"])
    assert game.pay_rent("aether", ("middle", 20)) == "waiting"
    assert game.cash["aether"] == 1500
    assert [a["card"] for a in game.table.asks_for("aether")] == ["sh_rent_dodge"]


def test_settling_before_the_seat_answers_is_refused(tmp_path):
    game = _setup(tmp_path, aether_holds=["sh_rent_dodge"])
    game.pay_rent("aether", ("middle", 20))
    with pytest.raises(GameError):
        game.settle_rent()


def test_passing_on_the_card_pays_the_rent_as_normal(tmp_path):
    game = _setup(tmp_path, aether_holds=["sh_rent_dodge"])
    game.pay_rent("aether", ("middle", 20))
    _answer(game, "aether", play=False)
    assert game.settle_rent() == "paid"
    assert game.cash["aether"] == 1460 and game.cash["aria"] == 1440 + 40
    assert game.hands["aether"] == ["sh_rent_dodge"]  # a pass keeps the card


def test_rent_dodge_avoids_the_payment_and_the_card_is_used_up(tmp_path):
    game = _setup(tmp_path, aether_holds=["sh_rent_dodge"])
    game.pay_rent("aether", ("middle", 20))
    _answer(game, "aether", play=True)
    assert game.settle_rent() == "avoided"
    assert game.cash["aether"] == 1500 and game.cash["aria"] == 1440
    assert game.hands["aether"] == []
    assert "RENT_AVOIDED" in [e["type"] for e in game.log.events()]


def test_check_fraud_means_the_owner_collects_the_rent_from_the_bank_instead(tmp_path):
    game = _setup(tmp_path, aether_holds=["sb_check_fraud"])
    game.pay_rent("aether", ("middle", 20))
    _answer(game, "aether", play=True)
    assert game.settle_rent() == "bank_paid"
    assert game.cash["aether"] == 1500  # the payer paid nothing
    assert game.cash["aria"] == 1440 + 40  # the owner still collected, from the Bank
    assert game.bank_paid == 40


def test_the_books_balance_when_the_bank_pays(tmp_path):
    game = _setup(tmp_path, aether_holds=["sb_check_fraud"])
    game.pay_rent("aether", ("middle", 20))
    _answer(game, "aether", play=True)
    game.settle_rent()
    deed_value = sum(d.price for d in game.deeds.deeds.values() if d.owner)
    assert sum(game.cash.values()) + deed_value - game.bank_paid == 1500 * 3


def test_a_rent_card_whose_effect_is_not_built_is_refused_and_moves_no_money(tmp_path):
    game = _setup(tmp_path, aether_holds=["ch_deflect_rent"])
    game.pay_rent("aether", ("middle", 20))
    _answer(game, "aether", play=True)
    with pytest.raises(GameError):
        game.settle_rent()
    assert game.cash["aether"] == 1500 and game.cash["aria"] == 1440


def test_a_seat_that_owes_nothing_because_it_owns_the_deed_opens_no_window(tmp_path):
    game = _setup(tmp_path)
    game.hands["aria"].append("sh_rent_dodge")
    assert game.pay_rent("aria", ("middle", 20)) is None
    assert game.table.blocked() is False


def test_a_game_rebuilt_from_its_log_after_a_check_fraud_has_the_same_cash(tmp_path):
    game = _setup(tmp_path, aether_holds=["sb_check_fraud"])
    game.pay_rent("aether", ("middle", 20))
    _answer(game, "aether", play=True)
    game.settle_rent()
    deeds = DeedTable()
    deeds.add_deed(Deed("one", "g", price=60, rents=[40, 20, 60, 180, 320, 450, 600]))
    deeds.place("one", ("middle", 20))
    replayed = Game.replay(EventLog.open(tmp_path / "g.jsonl"), deeds=deeds)
    assert replayed.cash == game.cash
    assert replayed.bank_paid == game.bank_paid
