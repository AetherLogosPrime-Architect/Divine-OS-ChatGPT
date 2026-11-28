"""Build a Board from lanes and bridges, refusing a bridge that is not real.

A bridge is a pair of ends, each (lane, index). The movement function reads one crossing row per
END, so a bridge becomes two rows; a square that two bridges share (a middle-lane spine square
joins both its neighbours) becomes one row with two neighbours.
"""

from engine.movement import Board, Lane


class BoardError(ValueError):
    """The board's own data is wrong. Never guessed past: a wrong cell is worse than a missing one."""


def board_from_bridges(lane_lengths, bridges):
    lanes = {name: Lane(name, length) for name, length in lane_lengths.items()}
    crossings: dict = {}
    for end_a, end_b in bridges:
        for lane, index in (end_a, end_b):
            if lane not in lanes:
                raise BoardError(f"bridge end names a lane that does not exist: {lane!r}")
            if not 0 <= index < lanes[lane].length:
                raise BoardError(f"bridge end {lane}:{index} is outside its lane of {lanes[lane].length}")
        if end_a[0] == end_b[0]:
            raise BoardError(f"a bridge joins two lanes, not a lane to itself: {end_a} {end_b}")
        crossings.setdefault(end_a, {})[end_b[0]] = end_b[1]
        crossings.setdefault(end_b, {})[end_a[0]] = end_a[1]
    return Board(lanes=lanes, crossings=crossings)
