"""One function owns how a piece moves. Faithful to the mod's book (Aria's reading).

Position is (board, lane, index, direction, parked). A crossing (a Transit Station)
is an edge from one lane's node to a partner node on a neighbouring lane. The roll
decides WHETHER a move that passes a crossing switches lanes (even switches, odd
stays); the seat only ever chooses WHICH neighbouring lane, and only when there
are two. Landing exactly on a crossing parks you there: the NEXT roll decides.

Deferred, written down so they are not lost: London Bridge / Holland Tunnel (a
different rule, total-based), Travel Vouchers (the player's own choice), the
jail board as a third board in this same table, Reverse, Swap Places.
"""

from dataclasses import dataclass, field, replace


@dataclass(frozen=True)
class Lane:
    name: str
    length: int


@dataclass(frozen=True)
class Position:
    board: str
    lane: str
    index: int
    direction: int = 1  # +1 clockwise, -1 reversed
    parked: bool = False  # standing exactly on a crossing, switch decided next roll


@dataclass(frozen=True)
class Board:
    lanes: dict
    crossings: dict  # (lane, index) -> {neighbour_lane: partner_index}
    neighbours: dict | None = None  # unused by move(); the crossing rows decide


@dataclass
class MoveResult:
    position: Position
    events: list = field(default_factory=list)


def _switch(board, pos, choose_lane, events):
    """Ride the crossing at pos to a neighbouring lane's partner node (free step)."""
    options = list(board.crossings[(pos.lane, pos.index)])
    if len(options) == 1:
        target = options[0]
    else:
        if choose_lane is None:
            raise ValueError(f"a seat must choose among {options} at {pos.lane}:{pos.index}")
        target = choose_lane(options)
        if target not in options:
            raise ValueError(f"{target!r} is not one of {options}")
        events.append(
            {
                "type": "LANE_CHOSEN",
                "at": [pos.lane, pos.index],
                "options": options,
                "chosen": target,
            }
        )
    partner = board.crossings[(pos.lane, pos.index)][target]
    events.append(
        {"type": "LANE_SWITCHED", "from": [pos.lane, pos.index], "to": [target, partner]}
    )
    return replace(pos, lane=target, index=partner, parked=False)


def move(board, start, steps, roll_total, choose_lane):
    """Move `steps` squares from `start`. `roll_total` decides parity at crossings."""
    events: list = []
    pos = start
    switches = roll_total % 2 == 0

    if pos.parked and (pos.lane, pos.index) in board.crossings:
        if switches:
            pos = _switch(board, pos, choose_lane, events)
        else:
            pos = replace(pos, parked=False)
    else:
        pos = replace(pos, parked=False)

    for remaining in range(steps, 0, -1):
        length = board.lanes[pos.lane].length
        pos = replace(pos, index=(pos.index + pos.direction) % length)
        events.append({"type": "STEPPED", "to": [pos.lane, pos.index]})
        at_crossing = (pos.lane, pos.index) in board.crossings
        if not at_crossing:
            continue
        if remaining == 1:
            pos = replace(pos, parked=True)  # landed exactly on it
            events.append({"type": "PARKED_ON_CROSSING", "at": [pos.lane, pos.index]})
        elif switches:
            pos = _switch(board, pos, choose_lane, events)

    return MoveResult(position=pos, events=events)
