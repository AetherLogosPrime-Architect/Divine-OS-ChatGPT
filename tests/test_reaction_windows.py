"""Reaction windows: at an event, ask ONLY the seats holding a card that could answer it.

This is the two-reason wait ("something is addressed to me") generalised, and the skip rule is what
keeps an eight-hour game from becoming sixteen: a seat that holds nothing that fits is never asked
and never waited on. The data is Aria's held-card file (the MOD's cards as read from the pictures),
used here as it is, not a copy: if her file changes, these tests read the change.

An event is described neutrally (who paid, who drew, who is targeted) and each seat sees it from its
own side: a rent payment is RENT_OWED_BY_ME to the payer and RENT_OWED_TO_ME to the payee.
"""

from pathlib import Path

import pytest

from engine.windows import load_held_cards, open_window

DATA = Path(__file__).resolve().parent.parent / "data" / "held_cards.json"


@pytest.fixture(scope="module")
def cards():
    return load_held_cards(DATA)


def _asked(window):
    return sorted((a.seat, a.card) for a in window)


def test_the_real_file_loads_with_all_its_cards(cards):
    assert len(cards) == 41
    assert cards["sh_just_say_no"]["kind"] == "reaction"


def test_the_payer_holding_a_rent_card_is_asked_and_everyone_else_is_skipped(cards):
    hands = {"aether": ["ch_deflect_rent"], "aria": ["sh_just_say_no"], "andrew": []}
    window = open_window({"type": "RENT_OWED", "payer": "aether", "payee": "aria"}, hands, cards)
    assert _asked(window) == [("aether", "ch_deflect_rent")]


def test_the_payee_holding_a_rent_card_for_the_owner_side_is_asked(cards):
    hands = {"aether": [], "aria": ["sb_you_forgot_the_tip"], "andrew": []}
    window = open_window({"type": "RENT_OWED", "payer": "aether", "payee": "aria"}, hands, cards)
    assert _asked(window) == [("aria", "sb_you_forgot_the_tip")]


def test_a_card_for_the_payee_side_is_not_asked_of_the_payer(cards):
    hands = {"aether": ["sb_you_forgot_the_tip"], "aria": [], "andrew": []}
    window = open_window({"type": "RENT_OWED", "payer": "aether", "payee": "aria"}, hands, cards)
    assert window == []


def test_a_seat_holding_nothing_is_never_asked(cards):
    window = open_window(
        {"type": "RENT_OWED", "payer": "aether", "payee": "aria"},
        {"aether": [], "aria": [], "andrew": []},
        cards,
    )
    assert window == []


def test_a_card_that_targets_only_one_seat_asks_that_seats_just_say_no(cards):
    hands = {"aether": ["sh_just_say_no"], "aria": ["sh_just_say_no"], "andrew": []}
    event = {"type": "CARD_PLAYED", "actor": "andrew", "targets": ["aether"]}
    assert _asked(open_window(event, hands, cards)) == [("aether", "sh_just_say_no")]


def test_a_card_that_targets_several_seats_cannot_be_answered_by_just_say_no(cards):
    hands = {"aether": ["sh_just_say_no"], "aria": ["sh_just_say_no"], "andrew": []}
    event = {"type": "CARD_PLAYED", "actor": "andrew", "targets": ["aether", "aria"]}
    assert open_window(event, hands, cards) == []


def test_a_card_drawn_can_be_ignored_only_by_the_drawer(cards):
    hands = {"aether": ["sh_just_say_no"], "aria": ["sh_just_say_no"], "andrew": []}
    event = {"type": "CARD_DRAWN", "seat": "aria"}
    assert _asked(open_window(event, hands, cards)) == [("aria", "sh_just_say_no")]


def test_a_just_say_no_can_be_answered_by_the_seat_it_was_played_against(cards):
    # the window reopening inside itself: the cancelled seat may cancel the cancel
    hands = {"aether": ["sh_just_say_no"], "aria": ["sh_just_say_no"], "andrew": []}
    event = {"type": "JUST_SAY_NO_PLAYED", "actor": "aria", "against": "aether"}
    assert _asked(open_window(event, hands, cards)) == [("aether", "sh_just_say_no")]


def test_an_auction_opening_asks_every_seat_that_holds_an_auction_card(cards):
    hands = {"aether": ["ch_always_bank_on_family"], "aria": ["ch_always_bank_on_family"], "andrew": []}
    window = open_window({"type": "AUCTION_OPENS"}, hands, cards)
    assert _asked(window) == [
        ("aether", "ch_always_bank_on_family"),
        ("aria", "ch_always_bank_on_family"),
    ]


def test_being_sent_to_jail_asks_only_the_seat_being_sent(cards):
    hands = {"aether": ["sb_avoid_jail"], "aria": ["sb_avoid_jail"], "andrew": []}
    window = open_window({"type": "SENT_TO_JAIL_PENDING", "seat": "aether"}, hands, cards)
    assert _asked(window) == [("aether", "sb_avoid_jail")]


def test_a_seat_holding_two_copies_is_asked_once_not_twice(cards):
    hands = {"aether": ["sb_avoid_jail", "sb_avoid_jail"], "aria": [], "andrew": []}
    window = open_window({"type": "SENT_TO_JAIL_PENDING", "seat": "aether"}, hands, cards)
    assert _asked(window) == [("aether", "sb_avoid_jail")]


def test_another_seats_movement_asks_every_other_seat_with_an_interrupt_card(cards):
    hands = {"aether": ["sh_interruption"], "aria": ["sh_interruption"], "andrew": []}
    window = open_window({"type": "MOVEMENT_RESOLVING", "seat": "aether"}, hands, cards)
    assert _asked(window) == [("aria", "sh_interruption")]


def test_a_rent_owed_also_counts_as_money_about_to_be_lost_for_the_payer(cards):
    # Aria 2026-11-28: a rent fires BOTH the narrow trigger and the general one, so a seat may answer
    # with whichever card it holds; the first card played ends the payment.
    hands = {"aether": ["ch_fatal_heart_attack"], "aria": [], "andrew": []}
    window = open_window({"type": "RENT_OWED", "payer": "aether", "payee": "aria"}, hands, cards)
    assert _asked(window) == [("aether", "ch_fatal_heart_attack")]


def test_a_tax_square_fires_both_the_tax_trigger_and_money_about_to_be_lost(cards):
    hands = {"aether": ["sh_relocate_to_tax_haven", "ch_fatal_heart_attack"], "aria": [], "andrew": []}
    window = open_window({"type": "TAX_DUE", "seat": "aether", "amount": 100}, hands, cards)
    assert _asked(window) == [
        ("aether", "ch_fatal_heart_attack"),
        ("aether", "sh_relocate_to_tax_haven"),
    ]


def test_a_seat_holding_both_is_asked_the_narrower_card_first(cards):
    # Aria's default, flagged for Dad: the narrower card keeps the money and the position, Fatal
    # Heart Attack costs the seat its position, so it is offered after.
    hands = {"aether": ["ch_fatal_heart_attack", "ch_deflect_rent"], "aria": [], "andrew": []}
    window = open_window({"type": "RENT_OWED", "payer": "aether", "payee": "aria"}, hands, cards)
    assert [a.card for a in window if a.seat == "aether"] == ["ch_deflect_rent", "ch_fatal_heart_attack"]


def test_any_other_forced_payment_is_money_about_to_be_lost_whatever_the_reason(cards):
    hands = {"aether": ["ch_fatal_heart_attack"], "aria": [], "andrew": []}
    for reason in ("fine", "court_fee", "card", "toll", "other"):
        window = open_window(
            {"type": "PAYMENT_DUE", "payer": "aether", "amount": 50, "reason": reason}, hands, cards
        )
        assert _asked(window) == [("aether", "ch_fatal_heart_attack")], reason


def test_a_payment_due_with_no_reason_is_refused_loudly(cards):
    with pytest.raises(ValueError):
        open_window({"type": "PAYMENT_DUE", "payer": "aether", "amount": 50}, {"aether": []}, cards)


def test_a_voluntary_spend_is_not_an_event_the_table_knows_so_it_never_opens_a_window(cards):
    # buying a property, a bid, an investment: the seat chose it, nothing is about to be lost
    with pytest.raises(ValueError):
        open_window({"type": "PROPERTY_BOUGHT", "seat": "aether"}, {"aether": []}, cards)


def test_an_own_turn_card_is_never_part_of_a_window(cards):
    # Loaded Die is played on the holder's own turn; the table does not stop to ask about it
    hands = {"aether": ["ch_loaded_die"], "aria": [], "andrew": []}
    window = open_window({"type": "RENT_OWED", "payer": "aether", "payee": "aria"}, hands, cards)
    assert window == []


_SAMPLES = [
    {"type": "RENT_OWED", "payer": "a", "payee": "b"},
    {"type": "TAX_DUE", "seat": "a", "amount": 100},
    {"type": "PAYMENT_DUE", "payer": "a", "amount": 50, "reason": "fine"},
    {"type": "CARD_DRAWN", "seat": "a"},
    {"type": "CARD_PLAYED", "actor": "b", "targets": ["a"]},
    {"type": "JUST_SAY_NO_PLAYED", "actor": "b", "against": "a"},
    {"type": "SENT_TO_JAIL_PENDING", "seat": "a"},
    {"type": "AUCTION_OPENS"},
    {"type": "MOVEMENT_RESOLVING", "seat": "b"},
]


def test_the_triggers_the_opener_maps_are_exactly_the_ones_the_table_below_produces():
    from engine.windows import MAPPED_TRIGGERS, _perspectives

    produced = set()
    for sample in _SAMPLES:
        for triggers in _perspectives(sample, ["a", "b"]).values():
            produced |= set(triggers)
    assert produced == set(MAPPED_TRIGGERS)


def test_the_reaction_triggers_in_the_file_that_the_opener_cannot_yet_open_are_named(cards):
    # A gap that is visible and pinned. If Aria adds a trigger, or I map one, this test fails and
    # the list below is updated on purpose; a trigger that quietly never opens a window is the bug.
    from engine.windows import MAPPED_TRIGGERS

    in_file = {
        trigger
        for card in cards.values()
        if card["kind"] == "reaction"
        for trigger in (card["reacts_to"] or [])
    }
    assert sorted(in_file - set(MAPPED_TRIGGERS)) == [
        "BIRTHDAY_GIFT_LANDED",
        "INVESTMENT_ABOUT_TO_CHANGE",
        "INVESTMENT_ABOUT_TO_DECREASE",
        "IN_JAIL",
        "TRAVEL_VOUCHER_EXPIRING",
    ]
    assert len(in_file) == 15  # ten mapped, five not


def test_an_event_the_table_does_not_know_is_refused_loudly(cards):
    with pytest.raises(ValueError):
        open_window({"type": "SOMETHING_NEW"}, {"aether": []}, cards)


def test_a_card_id_the_file_does_not_know_is_refused_loudly(cards):
    with pytest.raises(ValueError):
        open_window(
            {"type": "RENT_OWED", "payer": "aether", "payee": "aria"}, {"aether": ["no_such_card"]}, cards
        )
