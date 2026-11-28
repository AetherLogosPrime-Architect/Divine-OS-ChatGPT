"""The deed is the object; a square only points at one.

Why (Aria's Neighbour Dispute / Trading Spaces, agreed 2026-11-28): a property's position on the
board is not fixed. The deed (price, rent table, colour group, owner, buildings) travels; a
square holds whichever deed currently sits there; colour groups and monopolies follow the deed;
a player landing on a square pays the rent of the deed now there. Cheap now, expensive to
retrofit after rent code exists.
"""

import pytest

from engine.deeds import Deed, DeedError, DeedTable


def _table():
    table = DeedTable()
    table.add_deed(Deed("mediterranean", "brown", price=60, rents=[2, 10, 30, 90, 160, 250, 400]))
    table.add_deed(Deed("baltic", "brown", price=60, rents=[4, 20, 60, 180, 320, 450, 600]))
    table.add_deed(Deed("oriental", "light-blue", price=100, rents=[6, 30, 90, 270, 400, 550, 800]))
    table.place("mediterranean", ("second", 1))
    table.place("baltic", ("second", 3))
    table.place("oriental", ("second", 6))
    table.add_plain_square(("second", 4), "income-tax")
    return table


def test_a_square_points_at_a_deed():
    table = _table()
    assert table.deed_at(("second", 1)).name == "mediterranean"


def test_a_square_that_is_not_a_property_has_no_deed():
    assert _table().deed_at(("second", 4)) is None


def test_swapping_two_squares_moves_the_deeds_with_their_owner_and_buildings():
    table = _table()
    table.deeds["mediterranean"].owner = "aria"
    table.deeds["mediterranean"].rung = 5  # a hotel
    table.deeds["baltic"].owner = "aether"
    table.deeds["baltic"].rung = 3  # three houses
    table.swap(("second", 1), ("second", 3))
    assert table.deed_at(("second", 3)).name == "mediterranean"
    assert table.deed_at(("second", 3)).owner == "aria"
    assert table.deed_at(("second", 3)).rung == 5  # the hotel went with its property
    assert table.deed_at(("second", 1)).name == "baltic"
    assert table.deed_at(("second", 1)).owner == "aether"
    assert table.deed_at(("second", 1)).rung == 3  # their houses with theirs


def test_landing_pays_the_rent_of_the_deed_now_on_the_square():
    table = _table()
    table.deeds["mediterranean"].owner = "aria"
    table.deeds["baltic"].owner = "aether"
    before = table.rent_due(("second", 1))
    table.swap(("second", 1), ("second", 3))
    after = table.rent_due(("second", 1))
    assert (before.owner, before.amount) == ("aria", 2)
    assert (after.owner, after.amount) == ("aether", 4)


def test_rent_climbs_with_the_building_rung():
    table = _table()
    deed = table.deeds["baltic"]
    deed.owner = "aria"
    deed.rung = 2
    assert table.rent_due(("second", 3)).amount == 60


def test_a_mortgaged_deed_charges_no_rent():
    table = _table()
    deed = table.deeds["baltic"]
    deed.owner = "aria"
    deed.mortgaged = True
    assert table.rent_due(("second", 3)).amount == 0


def test_an_unowned_deed_charges_no_rent_and_names_no_owner():
    due = _table().rent_due(("second", 3))
    assert due.owner is None
    assert due.amount == 0


def test_colour_groups_follow_the_deed_so_a_monopoly_survives_a_swap():
    table = _table()
    table.deeds["mediterranean"].owner = "aria"
    table.deeds["baltic"].owner = "aria"
    assert table.owns_whole_group("aria", "brown") is True
    table.swap(("second", 1), ("second", 6))  # a brown deed moves to the light-blue slot
    assert table.owns_whole_group("aria", "brown") is True


def test_a_group_with_one_deed_held_by_another_seat_is_not_a_monopoly():
    table = _table()
    table.deeds["mediterranean"].owner = "aria"
    table.deeds["baltic"].owner = "aether"
    assert table.owns_whole_group("aria", "brown") is False


def test_swapping_a_property_with_a_plain_square_is_refused():
    with pytest.raises(DeedError):
        _table().swap(("second", 1), ("second", 4))


def test_a_deed_cannot_sit_on_two_squares():
    table = _table()
    with pytest.raises(DeedError):
        table.place("baltic", ("second", 9))


def test_a_rung_past_the_rent_table_is_refused():
    table = _table()
    with pytest.raises(DeedError):
        table.set_rung("baltic", 99)
