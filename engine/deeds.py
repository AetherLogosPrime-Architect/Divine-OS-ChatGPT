"""The deed is the object; a square only points at one.

A property's position on the board is not fixed (Neighbour Dispute, Trading Spaces). The deed
(price, rent table, colour group, owner, building rung, mortgage) travels; a square holds
whichever deed currently sits there; colour groups follow the deed; a landing pays the rent of the
deed now on the square. The rent table is indexed by rung: 0 none, 1 to 4 houses, 5 hotel,
6 skyscraper (Aria's building ladder: damage and renovation are "move N rungs").

Not here yet, written down so it is not lost: the building rules (even-building, majority), the
monopoly doubling of base rent, the Pay-Corner and card interactions, and mortgaging as a move
with its own payments. This is the object and its position, nothing more.
"""

from dataclasses import dataclass, field


class DeedError(ValueError):
    """The table's own data or a move on it is wrong. Never guessed past."""


@dataclass
class Deed:
    name: str
    group: str
    price: int
    rents: list
    owner: str | None = None
    rung: int = 0
    mortgaged: bool = False


@dataclass(frozen=True)
class RentDue:
    owner: str | None
    amount: int


@dataclass
class DeedTable:
    deeds: dict = field(default_factory=dict)  # name -> Deed
    _squares: dict = field(default_factory=dict)  # square -> deed name, or None for a plain square
    _kinds: dict = field(default_factory=dict)  # plain square -> what it is

    def add_deed(self, deed: Deed) -> None:
        if deed.name in self.deeds:
            raise DeedError(f"deed {deed.name!r} already exists")
        self.deeds[deed.name] = deed

    def place(self, name: str, square) -> None:
        if name not in self.deeds:
            raise DeedError(f"no such deed: {name!r}")
        if name in self._squares.values():
            raise DeedError(f"deed {name!r} already sits on a square")
        if square in self._squares:
            raise DeedError(f"square {square} is already taken")
        self._squares[square] = name

    def add_plain_square(self, square, kind: str) -> None:
        if square in self._squares:
            raise DeedError(f"square {square} is already taken")
        self._squares[square] = None
        self._kinds[square] = kind

    def deed_at(self, square):
        name = self._squares.get(square)
        return self.deeds[name] if name is not None else None

    def swap(self, square_a, square_b) -> None:
        """Swap the deeds on two squares; each deed keeps its owner and buildings."""
        for square in (square_a, square_b):
            if self._squares.get(square) is None:
                raise DeedError(f"{square} holds no deed; only properties can swap")
        self._squares[square_a], self._squares[square_b] = (
            self._squares[square_b],
            self._squares[square_a],
        )

    def rent_due(self, square) -> RentDue:
        deed = self.deed_at(square)
        if deed is None or deed.owner is None or deed.mortgaged:
            return RentDue(deed.owner if deed else None, 0)
        return RentDue(deed.owner, deed.rents[deed.rung])

    def owns_whole_group(self, seat: str, group: str) -> bool:
        members = [d for d in self.deeds.values() if d.group == group]
        return bool(members) and all(d.owner == seat for d in members)

    def set_rung(self, name: str, rung: int) -> None:
        deed = self.deeds[name]
        if not 0 <= rung < len(deed.rents):
            raise DeedError(f"{name} has no rung {rung}; its rent table has {len(deed.rents)} rows")
        deed.rung = rung
