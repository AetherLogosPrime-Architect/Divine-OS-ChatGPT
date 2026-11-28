"""Investment math. Dice come in as values; the rolls themselves live in the log.

FAITHFUL is the mod as printed. OURS carries Dad's two changes of 2026-11-28, each with
its reason: a $20 start (a change to $0 is always $0, so the dice did nothing) and a
fair up/down die (three and three, half red and half green).
"""

import math
from dataclasses import dataclass

MAX_REINVEST = 300  # standard maximum; cards may raise it

_AMOUNT_FACES = (("usd", 100), ("pct", 20), ("pct", 30), ("usd", 50), ("pct", 15), ("pct", 50))


@dataclass(frozen=True)
class Rules:
    start_investment: int
    up_down_faces: tuple
    amount_faces: tuple
    scheme_up_pct: int = 10  # green arrow on the Scheme die
    scheme_down_pct: int = 5  # red arrow on the Scheme die


FAITHFUL = Rules(
    start_investment=0,
    up_down_faces=("up", "up", "up", "up", "down", "down"),
    amount_faces=_AMOUNT_FACES,
)

OURS = Rules(
    start_investment=20,
    up_down_faces=("up", "up", "up", "down", "down", "down"),
    # Dad 2026-11-28: the mod's $100 and $50 faces were printing money; dice nudge,
    # spaces (Investment, cards) do the big moves.
    amount_faces=(("usd", 10), ("usd", 20), ("pct", 5), ("pct", 10), ("pct", 15), ("pct", 20)),
    scheme_up_pct=10,
    scheme_down_pct=10,  # the mod's red arrow is 5%, so its Scheme die leans up; ours is even
)


def round_dollars(x):
    """Nearest whole dollar, halves up (the book rounds $195.80 to $196)."""
    return math.floor(x + 0.5)


def apply_change(investment, direction, amount):
    kind, value = amount
    delta = value if kind == "usd" else investment * value / 100
    result = investment + delta if direction == "up" else investment - delta
    return max(0, round_dollars(result))


def opening_bell(investment, direction, amount):
    """Roll the two grey dice (given as values) and modify the investment."""
    return apply_change(investment, direction, amount)


def scheme_arrow(investment, direction, rules):
    """The Scheme die's green or red arrow. Does nothing to an empty investment."""
    pct = rules.scheme_up_pct if direction == "up" else rules.scheme_down_pct
    return apply_change(investment, direction, ("pct", pct))


def pass_or_land(investment, landed, reinvest):
    """Passing pays double, landing pays triple; then reset and reinvest up to the maximum."""
    if reinvest > MAX_REINVEST:
        raise ValueError(f"cannot reinvest more than {MAX_REINVEST} without a card")
    payout = investment * (3 if landed else 2)
    return payout, reinvest
