"""The main board as Aria read it off MainBoard.png (2026-11-28, one reading of the pictures).

Index 0 on every lane is its bottom-right corner, counting clockwise. If a play or a rule shows a
bridge is wrong, it is one line here. The bottom side has no third-core bridge: the third lane's
and the core's bottom spine squares are Telephone Company and Wild Card, not railroads.
"""

from engine.board import board_from_bridges

MAIN_LANES = {"outer": 64, "middle": 48, "third": 32, "core": 16}

MAIN_BRIDGES = [
    # outer-middle, all four sides
    (("outer", 8), ("middle", 6)),
    (("outer", 24), ("middle", 18)),
    (("outer", 40), ("middle", 30)),
    (("outer", 56), ("middle", 42)),
    # middle-third, all four sides
    (("middle", 6), ("third", 4)),
    (("middle", 18), ("third", 12)),
    (("middle", 30), ("third", 20)),
    (("middle", 42), ("third", 28)),
    # third-core, three sides only
    (("third", 12), ("core", 6)),
    (("third", 20), ("core", 10)),
    (("third", 28), ("core", 14)),
]


def main_board():
    return board_from_bridges(MAIN_LANES, MAIN_BRIDGES)
