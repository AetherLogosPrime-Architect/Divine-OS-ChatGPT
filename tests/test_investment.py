"""Investment math, from the two rulebooks. Dice values arrive as data (they live in the log).

Opening Bell: two grey dice, one UP/DOWN, one HOW MUCH ($100, 20%, 30%, $50, 15%, 50%).
Every change rounds to the nearest whole dollar, halves up ($178 +10% -> $196).
Passing Investment: collect 2x, landing: collect 3x, then reset to 0 and reinvest up to $300.
Mod default: start at $0, up/down die is 4 up 2 down. OURS (Dad 2026-11-28): start at $20, 3 up 3 down.
"""

import pytest

from engine.investment import (
    FAITHFUL,
    OURS,
    apply_change,
    opening_bell,
    pass_or_land,
    round_dollars,
)


def test_the_books_own_example_178_up_ten_percent_is_196():
    assert apply_change(178, "up", ("pct", 10)) == 196


def test_halves_round_up_not_to_even():
    assert round_dollars(0.5) == 1
    assert round_dollars(2.5) == 3
    assert round_dollars(196.4) == 196


def test_a_dollar_amount_adds_or_subtracts_and_never_goes_below_zero():
    assert apply_change(120, "up", ("usd", 100)) == 220
    assert apply_change(120, "down", ("usd", 100)) == 20
    assert apply_change(50, "down", ("usd", 100)) == 0


def test_a_percent_down_shrinks_it():
    assert apply_change(200, "down", ("pct", 50)) == 100


def test_zero_investment_is_unchanged_by_percent_which_is_why_dad_started_it_at_twenty():
    assert apply_change(0, "up", ("pct", 50)) == 0


def test_opening_bell_with_the_mod_start_does_nothing_even_on_a_good_roll():
    assert opening_bell(FAITHFUL.start_investment, "up", ("pct", 50)) == 0


def test_opening_bell_with_our_start_moves_the_number():
    assert OURS.start_investment == 20
    assert opening_bell(OURS.start_investment, "up", ("pct", 50)) == 30
    assert opening_bell(OURS.start_investment, "down", ("pct", 50)) == 10
    assert opening_bell(OURS.start_investment, "down", ("usd", 50)) == 0


def test_a_dollar_roll_on_twenty_is_a_big_swing_which_is_the_point():
    assert opening_bell(20, "up", ("usd", 100)) == 120


def test_die_faces_mod_is_four_up_two_down_ours_is_three_and_three():
    assert sorted(FAITHFUL.up_down_faces) == ["down", "down", "up", "up", "up", "up"]
    assert sorted(OURS.up_down_faces) == ["down", "down", "down", "up", "up", "up"]


def test_the_mod_amount_die_has_the_six_printed_faces():
    expected = [("usd", 100), ("pct", 20), ("pct", 30), ("usd", 50), ("pct", 15), ("pct", 50)]
    assert sorted(FAITHFUL.amount_faces) == sorted(expected)


def test_our_amount_die_nudges_it_the_spaces_do_the_big_moves():
    # Dad 2026-11-28: $100 on a $20 balance is printing money; dice nudge, spaces shove.
    assert sorted(OURS.amount_faces) == sorted(
        [("usd", 10), ("usd", 20), ("pct", 5), ("pct", 10), ("pct", 15), ("pct", 20)]
    )


def test_no_face_of_our_die_can_move_a_twenty_dollar_start_by_more_than_twenty():
    for face in OURS.amount_faces:
        for direction in ("up", "down"):
            assert abs(opening_bell(20, direction, face) - 20) <= 20


def test_the_scheme_die_arrows_in_the_mod_are_up_ten_down_five():
    assert FAITHFUL.scheme_up_pct == 10
    assert FAITHFUL.scheme_down_pct == 5


def test_our_scheme_die_arrows_are_even_up_ten_down_ten():
    # Dad 2026-11-28: keep it fair, like the other die.
    assert OURS.scheme_up_pct == 10
    assert OURS.scheme_down_pct == 10


def test_scheme_arrow_applies_the_rules_percent_and_does_nothing_at_zero():
    from engine.investment import scheme_arrow

    assert scheme_arrow(200, "up", FAITHFUL) == 220
    assert scheme_arrow(200, "down", FAITHFUL) == 190
    assert scheme_arrow(200, "down", OURS) == 180
    assert scheme_arrow(0, "up", OURS) == 0


def test_passing_pays_double_then_resets_and_allows_reinvesting_up_to_300():
    # Book's example: 360 invested, pass Investment -> 720 collected, reinvest 300.
    payout, new_investment = pass_or_land(360, landed=False, reinvest=300)
    assert payout == 720
    assert new_investment == 300


def test_landing_pays_triple():
    payout, new_investment = pass_or_land(100, landed=True, reinvest=0)
    assert payout == 300
    assert new_investment == 0


def test_reinvest_over_three_hundred_is_refused_without_a_card():
    with pytest.raises(ValueError):
        pass_or_land(100, landed=False, reinvest=301)


def test_no_investment_means_nothing_to_collect_but_you_may_still_invest():
    payout, new_investment = pass_or_land(0, landed=False, reinvest=200)
    assert payout == 0
    assert new_investment == 200
