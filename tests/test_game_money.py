"""Seats, cash, buying a property and paying rent, every change a logged event.

The table owns the rules and the state and a seat only proposes a move; money moves only through
these functions, and each move is an event in the hash-chained log (so a save is the log). Faithful
to the mod first: buy a property you land on at its price, or it goes to auction (not built yet and
named plainly: an unaffordable or declined buy returns "auction" and does nothing else). Rent goes
to the deed's owner at the deed's current rung. Going broke is its own later piece (the obligation
record); here an unpayable rent is refused loudly, never silently clipped.
"""

import pytest

from engine.deeds import Deed, DeedTable
from engine.event_log import EventLog
from engine.game import Game, GameError


def _game(tmp_path, cash=1500):
    table = DeedTable()
    table.add_deed(Deed("baltic", "brown", price=60, rents=[4, 20, 60, 180, 320, 450, 600]))
    table.add_deed(Deed("oriental", "light-blue", price=100, rents=[6, 30, 90, 270, 400, 550, 800]))
    table.place("baltic", ("second", 3))
    table.place("oriental", ("second", 6))
    table.add_plain_square(("second", 4), "income-tax")
    log = EventLog.create(tmp_path / "g.jsonl", rules_version="faithful-1")
    return Game(log=log, deeds=table, seats=["aether", "aria", "andrew"], starting_cash=cash)


def test_every_seat_starts_with_the_same_cash(tmp_path):
    game = _game(tmp_path, cash=1500)
    assert game.cash == {"aether": 1500, "aria": 1500, "andrew": 1500}


def test_buying_an_unowned_property_takes_its_price_and_names_the_owner(tmp_path):
    game = _game(tmp_path)
    result = game.buy("aether", ("second", 3))
    assert result == "bought"
    assert game.cash["aether"] == 1440
    assert game.deeds.deed_at(("second", 3)).owner == "aether"


def test_a_purchase_is_a_logged_event_carrying_who_what_and_how_much(tmp_path):
    game = _game(tmp_path)
    game.buy("aether", ("second", 3))
    last = list(game.log.events())[-1]
    assert last["type"] == "PROPERTY_BOUGHT"
    assert (last["seat"], last["deed"], last["price"]) == ("aether", "baltic", 60)


def test_you_cannot_buy_what_is_already_owned(tmp_path):
    game = _game(tmp_path)
    game.buy("aether", ("second", 3))
    with pytest.raises(GameError):
        game.buy("aria", ("second", 3))


def test_a_buy_you_cannot_afford_goes_to_auction_and_changes_nothing(tmp_path):
    game = _game(tmp_path, cash=50)
    assert game.buy("aether", ("second", 3)) == "auction"
    assert game.cash["aether"] == 50
    assert game.deeds.deed_at(("second", 3)).owner is None


def test_you_cannot_buy_a_square_that_is_not_a_property(tmp_path):
    with pytest.raises(GameError):
        _game(tmp_path).buy("aether", ("second", 4))


def test_rent_moves_cash_from_the_lander_to_the_owner_at_the_deeds_rung(tmp_path):
    game = _game(tmp_path)
    game.buy("aether", ("second", 3))
    game.deeds.set_rung("baltic", 2)  # two houses
    game.pay_rent("aria", ("second", 3))
    assert game.cash["aria"] == 1500 - 60
    assert game.cash["aether"] == 1440 + 60


def test_a_rent_payment_is_a_logged_event(tmp_path):
    game = _game(tmp_path)
    game.buy("aether", ("second", 3))
    game.pay_rent("aria", ("second", 3))
    last = list(game.log.events())[-1]
    assert last["type"] == "RENT_PAID"
    assert (last["payer"], last["payee"], last["amount"]) == ("aria", "aether", 4)


def test_the_owner_landing_on_their_own_property_pays_nothing(tmp_path):
    game = _game(tmp_path)
    game.buy("aether", ("second", 3))
    before = dict(game.cash)
    game.pay_rent("aether", ("second", 3))
    assert game.cash == before


def test_no_rent_is_due_on_an_unowned_or_mortgaged_property(tmp_path):
    game = _game(tmp_path)
    before = dict(game.cash)
    game.pay_rent("aria", ("second", 3))  # unowned
    game.buy("aether", ("second", 3))
    game.deeds.deeds["baltic"].mortgaged = True
    game.pay_rent("aria", ("second", 3))
    assert game.cash["aria"] == before["aria"]


def test_rent_a_seat_cannot_pay_is_refused_loudly_never_clipped(tmp_path):
    game = _game(tmp_path, cash=1500)
    game.buy("aether", ("second", 6))
    game.deeds.set_rung("oriental", 6)  # a skyscraper: 800
    game.cash["aria"] = 100
    with pytest.raises(GameError):
        game.pay_rent("aria", ("second", 6))
    assert game.cash["aria"] == 100


def test_cash_is_conserved_by_a_rent_payment(tmp_path):
    game = _game(tmp_path)
    game.buy("aether", ("second", 3))
    total_before = sum(game.cash.values())
    game.pay_rent("andrew", ("second", 3))
    assert sum(game.cash.values()) == total_before


def _fresh_board():
    table = DeedTable()
    table.add_deed(Deed("baltic", "brown", price=60, rents=[4, 20, 60, 180, 320, 450, 600]))
    table.add_deed(Deed("oriental", "light-blue", price=100, rents=[6, 30, 90, 270, 400, 550, 800]))
    table.place("baltic", ("second", 3))
    table.place("oriental", ("second", 6))
    table.add_plain_square(("second", 4), "income-tax")
    return table


def test_a_game_rebuilt_from_its_log_alone_has_the_same_cash_and_owners(tmp_path):
    game = _game(tmp_path)
    game.buy("aether", ("second", 3))
    game.buy("aria", ("second", 6))
    game.pay_rent("andrew", ("second", 3))
    game.pay_rent("aether", ("second", 6))
    replayed = Game.replay(EventLog.open(tmp_path / "g.jsonl"), deeds=_fresh_board())
    assert replayed.cash == game.cash
    assert replayed.deeds.deeds["baltic"].owner == "aether"
    assert replayed.deeds.deeds["oriental"].owner == "aria"


def test_replay_never_rolls_or_decides_anything_it_only_applies_what_was_recorded(tmp_path):
    game = _game(tmp_path)
    game.buy("aether", ("second", 3))
    events_before = len(list(game.log.events()))
    Game.replay(EventLog.open(tmp_path / "g.jsonl"), deeds=_fresh_board())
    assert len(list(EventLog.open(tmp_path / "g.jsonl").events())) == events_before
