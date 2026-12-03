"""Where each square of the two main boards sits on their pictures, as fractions of the picture (0..1).

Each main board is a square picture with four rings. Every ring has the same shape: four corner squares and the same
number of side squares on each side. Index 0 of every lane is the bottom-right corner, and the count runs clockwise:
along the bottom to the left, up the left side, along the top to the right, down the right side. That is the
numbering engine/main_board.py uses for the first board; the second board uses the same rule.

The ring boxes were measured off the pictures and are checked by drawing the result back onto them
(table/draw_overlay.py), not trusted. The jail board is a different shape and is not here yet.
"""

# Measured on the 1932-pixel view of each picture; kept as fractions so any size of the picture works.
VIEW = 1932.0

# board -> lane -> (left, top, right, bottom, corner size, side cells per side), in 1932-pixel view units
BOARDS = {
    "main": {
        "outer": (20, 20, 1912, 1912, 198, 15),
        "middle": (237, 237, 1700, 1700, 196, 11),
        "third": (437, 437, 1500, 1500, 192, 7),
        "core": (650, 653, 1302, 1305, 180, 3),
    },
    "second": {
        "outer": (15, 15, 1917, 1917, 180, 17),
        "middle": (197, 197, 1735, 1735, 188, 13),
        "third": (387, 387, 1545, 1545, 183, 9),
        "core": (570, 570, 1362, 1362, 180, 5),
    },
    # the jail board has only two rings, and its corners are bigger than the main boards' corners
    "jail": {
        "outer": (15, 15, 1920, 1920, 290, 9),
        "inner": (327, 327, 1607, 1607, 283, 5),
    },
}

PICTURES = {"main": "MainBoard.png", "second": "SecondBoard.png", "jail": "JailBoard.png"}


def lane_length(board: str, lane: str) -> int:
    return 4 + 4 * BOARDS[board][lane][5]


def square_box(board: str, lane: str, index: int):
    """The square's box as (left, top, right, bottom) fractions of the picture."""
    left, top, right, bottom, corner, cells = BOARDS[board][lane]
    length = lane_length(board, lane)
    if not 0 <= index < length:
        raise ValueError(f"{board} {lane} has squares 0..{length - 1}, not {index}")
    per_side = cells + 1  # a corner plus its side's cells, so index // per_side picks the side
    side, step = divmod(index, per_side)
    span = (right - left) - 2 * corner
    cell = span / cells
    if step == 0:  # a corner: bottom-right, bottom-left, top-left, top-right
        x0, y0 = [(right - corner, bottom - corner), (left, bottom - corner), (left, top), (right - corner, top)][side]
        box = (x0, y0, x0 + corner, y0 + corner)
    elif side == 0:  # along the bottom, moving left from the bottom-right corner
        x1 = right - corner - (step - 1) * cell
        box = (x1 - cell, bottom - corner, x1, bottom)
    elif side == 1:  # up the left side
        y1 = bottom - corner - (step - 1) * cell
        box = (left, y1 - cell, left + corner, y1)
    elif side == 2:  # along the top, moving right
        x0 = left + corner + (step - 1) * cell
        box = (x0, top, x0 + cell, top + corner)
    else:  # down the right side
        y0 = top + corner + (step - 1) * cell
        box = (right - corner, y0, right, y0 + cell)
    return tuple(v / VIEW for v in box)


def square_center(board: str, lane: str, index: int):
    left, top, right, bottom = square_box(board, lane, index)
    return ((left + right) / 2, (top + bottom) / 2)
