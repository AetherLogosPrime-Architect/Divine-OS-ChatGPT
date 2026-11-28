"""Seats, cash, buying and rent. Every change of money or ownership is a logged event.

The table owns the rules and the state; a seat only proposes. State is rebuilt from the log alone:
`Game.replay` applies what was recorded and decides nothing, rolls nothing, and writes nothing.

Faithful first. Not here yet, named so they are not lost: auctions (an unaffordable or declined buy
returns "auction" and changes nothing), bankruptcy and the obligation record (an unpayable rent is
refused loudly, never clipped), trades and rent-in-trade (Dad's stipulation, ours), pay corners,
and the per-seat projection of the log that hides held cards.

KNOWN GAP, written down on purpose: building rungs and mortgages are not events yet, so a replay
restores cash and owners but NOT buildings or mortgages. A rent paid at a raised rung replays
correctly (the amount is in the event), but the rung itself is lost. Building and mortgage events
come with the building rules; until then a saved game with buildings is not a faithful save.
"""

import random
from dataclasses import dataclass, field

from engine.deeds import Deed, DeedTable
from engine.event_log import EventLog
from engine.movement import Position, move
from engine.windows import open_window

_BOARD = "main"
# The speed die: 1, 2 and 3 pips, Mr. Monopoly twice, and the Bus (SpeedDieFaces.png). A roll of
# 1 to 6 picks a face in this order, so a test or a replay never needs a die object.
SPEED_FACES = {1: "1", 2: "2", 3: "3", 4: "MR", 5: "MR", 6: "BUS"}
_BONUS_NAMES = {"MR": "MR_MONOPOLY", "BUS": "BUS"}
_MAX_DOUBLES = 3
# Event kinds the move function emits that are worth keeping in the log. Each single step is not:
# the start, the roll and the end say where a token went; the lane events say why it changed lanes.
_KEPT_MOVE_EVENTS = {"LANE_CHOSEN", "LANE_SWITCHED", "PARKED_ON_CROSSING"}


class GameError(ValueError):
    """A move the table refuses."""


@dataclass(frozen=True)
class Landing:
    square: tuple
    deed: Deed | None


@dataclass
class TurnResult:
    rolls: list = field(default_factory=list)
    landings: list = field(default_factory=list)
    bonus_pending: list = field(default_factory=list)
    went_to_jail: bool = False


class Game:
    def __init__(
        self,
        log: EventLog,
        deeds: DeedTable,
        seats: list,
        starting_cash: int,
        board=None,
        start=None,
        table=None,
        hands=None,
        cards=None,
    ):
        self.table = table
        self.hands = hands if hands is not None else {}
        self.cards = cards if cards is not None else {}
        self.bank_paid = 0  # rent the Bank paid an owner (Check Fraud); the books subtract it
        self.pending_rent = None
        self.log = log
        self.deeds = deeds
        self.board = board
        self.seats = list(seats)
        self.cash = {seat: starting_cash for seat in self.seats}
        self.positions = {}
        self.in_jail = {seat: False for seat in self.seats}
        self.jail_count = {seat: 0 for seat in self.seats}
        if start is not None:
            self.positions = {seat: Position(_BOARD, start[0], start[1]) for seat in self.seats}
        self.log.append(
            "SEATS_SEATED",
            seats=self.seats,
            starting_cash=starting_cash,
            start=list(start) if start is not None else None,
        )

    @classmethod
    def replay(cls, log: EventLog, deeds: DeedTable, board=None) -> "Game":
        """Rebuild a game from its log. Applies recorded events; never appends, rolls or decides."""
        game = cls.__new__(cls)
        game.log = log
        game.deeds = deeds
        game.board = board
        game.table = None
        game.hands = {}
        game.cards = {}
        game.bank_paid = 0
        game.pending_rent = None
        game.seats = []
        game.cash = {}
        game.positions = {}
        game.in_jail = {}
        game.jail_count = {}
        for event in log.events():
            kind = event["type"]
            if kind == "SENT_TO_JAIL":
                game.in_jail[event["seat"]] = True
                game.jail_count[event["seat"]] = event["jail_count"]
            elif kind == "SEATS_SEATED":
                game.seats = list(event["seats"])
                game.in_jail = {seat: False for seat in game.seats}
                game.jail_count = {seat: 0 for seat in game.seats}
                game.cash = {seat: event["starting_cash"] for seat in game.seats}
                if event.get("start") is not None:
                    lane, index = event["start"]
                    game.positions = {seat: Position(_BOARD, lane, index) for seat in game.seats}
            elif kind == "MOVED":
                lane, index = event["to"]
                game.positions[event["seat"]] = Position(
                    _BOARD, lane, index, event["direction"], event["parked"]
                )
            elif kind == "PROPERTY_BOUGHT":
                game.cash[event["seat"]] -= event["price"]
                deeds.deeds[event["deed"]].owner = event["seat"]
            elif kind == "RENT_PAID":
                game.cash[event["payer"]] -= event["amount"]
                game.cash[event["payee"]] += event["amount"]
            elif kind == "RENT_STOLEN":
                game.cash[event["payer"]] += event["amount"]
                game.bank_paid += event["amount"]
            elif kind == "RENT_PAID_BY_BANK":
                game.cash[event["payee"]] += event["amount"]
                game.bank_paid += event["amount"]
        return game

    def move_seat(self, seat: str, rng=None, choose_lane=None) -> Landing:
        """Roll two normal dice (an event), move over the board, and report where it landed.

        The lane choice, when the roll switches lanes at a middle-lane crossing, comes from
        `choose_lane`; the move function raises if one is needed and none was given.
        """
        if self.board is None or seat not in self.positions:
            raise GameError("this game has no board or this seat has no position")
        values = self.log.roll_dice(seat=seat, sides=[6, 6], rng=rng)
        return self._move(seat, sum(values), values, choose_lane)

    def _move(self, seat: str, total: int, roll: list, choose_lane) -> Landing:
        """Move `total` squares (the roll's parity decides lane switches) and log it."""
        start = self.positions[seat]
        result = move(self.board, start, steps=total, roll_total=total, choose_lane=choose_lane)
        for event in result.events:
            if event["type"] in _KEPT_MOVE_EVENTS:
                fields = {k: v for k, v in event.items() if k != "type"}
                self.log.append(event["type"], seat=seat, **fields)
        end = result.position
        self.log.append(
            "MOVED",
            seat=seat,
            roll=roll,
            **{"from": [start.lane, start.index]},
            to=[end.lane, end.index],
            direction=end.direction,
            parked=end.parked,
        )
        self.positions[seat] = end
        square = (end.lane, end.index)
        return Landing(square=square, deed=self.deeds.deed_at(square))

    def _direct_move(self, seat: str, square, roll: list) -> Landing:
        """Move directly to a square (a triple): no crossings, no pay corners, no lane choice."""
        start = self.positions[seat]
        lane, index = square
        end = Position(_BOARD, lane, index)
        self.log.append(
            "MOVED",
            seat=seat,
            roll=roll,
            **{"from": [start.lane, start.index]},
            to=[lane, index],
            direction=end.direction,
            parked=end.parked,
            direct=True,
        )
        self.positions[seat] = end
        return Landing(square=(lane, index), deed=self.deeds.deed_at((lane, index)))

    def _resolve_landing(self, seat: str, landing: Landing, buy_decision) -> None:
        deed = landing.deed
        if deed is None:
            return
        if deed.owner is None:
            if buy_decision is not None and buy_decision(deed):
                self.buy(seat, landing.square)
        else:
            self.pay_rent(seat, landing.square)

    def _send_to_jail(self, seat: str, reason: str) -> None:
        self.in_jail[seat] = True
        self.jail_count[seat] += 1
        self.log.append("SENT_TO_JAIL", seat=seat, reason=reason, jail_count=self.jail_count[seat])

    def take_turn(
        self, seat: str, rng=None, choose_lane=None, buy_decision=None, triple_destination=None
    ) -> TurnResult:
        """One turn in the rulebook's Movement Order: roll, move, resolve, bonus, doubles, repeat.

        Two regular dice plus the speed die. Pips on the speed die add to the move; Mr. Monopoly
        and the Bus move by the two regular dice and leave a bonus move PENDING (not built, and
        never faked). Doubles roll again; the third doubles sends you to Jail instead of moving; a
        triple of 1 to 3 moves you directly to any space and ends the roll, and is not punished
        by the three-doubles rule. Going to Jail ends the turn.
        """
        if self.board is None or seat not in self.positions:
            raise GameError("this game has no board or this seat has no position")
        if self.in_jail.get(seat):
            raise GameError(f"{seat} is in Jail and the jail board is not built yet")
        pick = rng if rng is not None else (lambda: random.randint(1, 6))
        result = TurnResult()
        doubles = 0
        while True:
            white = self.log.roll_dice(seat=seat, sides=[6, 6], rng=pick)
            speed_roll = pick()
            face = SPEED_FACES[speed_roll]
            self.log.append("DICE_ROLLED", seat=seat, die="speed", face=face, value=speed_roll)
            a, b = white
            pips = int(face) if face.isdigit() else None
            result.rolls.append({"white": [a, b], "speed": face})
            roll = [a, b, face]
            if pips is not None and a == b == pips:
                if triple_destination is None:
                    raise GameError("a triple needs a destination from the seat")
                landing = self._direct_move(seat, triple_destination(), roll)
                result.landings.append(landing)
                self._resolve_landing(seat, landing, buy_decision)
                return result
            is_double = a == b
            if is_double:
                doubles += 1
                if doubles == _MAX_DOUBLES:
                    self._send_to_jail(seat, "three doubles in a row")
                    result.went_to_jail = True
                    return result
            total = a + b + (pips or 0)
            landing = self._move(seat, total, roll, choose_lane)
            result.landings.append(landing)
            self._resolve_landing(seat, landing, buy_decision)
            if face in _BONUS_NAMES:
                self.log.append("BONUS_PENDING", seat=seat, kind=_BONUS_NAMES[face])
                result.bonus_pending.append(_BONUS_NAMES[face])
            if not is_double:
                return result

    def buy(self, seat: str, square) -> str:
        deed = self.deeds.deed_at(square)
        if deed is None:
            raise GameError(f"{square} is not a property")
        if deed.owner is not None:
            raise GameError(f"{deed.name} is already owned by {deed.owner}")
        if self.cash[seat] < deed.price:
            return "auction"
        self.cash[seat] -= deed.price
        deed.owner = seat
        self.log.append("PROPERTY_BOUGHT", seat=seat, deed=deed.name, price=deed.price)
        return "bought"

    def pay_rent(self, payer: str, square) -> str | None:
        """Owe rent. Returns None (nothing owed), "paid", or "waiting" (a seat holds a card that
        could answer it; no money moves until `settle_rent`)."""
        due = self.deeds.rent_due(square)
        if due.owner is None or due.owner == payer or due.amount == 0:
            return None
        if self.pending_rent is not None:
            raise GameError("a rent is already waiting to be settled")
        if self.table is not None:
            event = {"type": "RENT_OWED", "payer": payer, "payee": due.owner, "amount": due.amount}
            window = self.table.open_window(event, open_window(event, self.hands, self.cards))
            if window is not None:
                self.pending_rent = {"window": window, "payer": payer, "payee": due.owner,
                                     "amount": due.amount}
                return "waiting"
        self._collect(payer, due.owner, due.amount)
        return "paid"

    def _collect(self, payer: str, payee: str, amount: int) -> None:
        if self.cash[payer] < amount:
            raise GameError(
                f"{payer} holds {self.cash[payer]} and owes {amount}: the obligation record is "
                "not built yet, so this is refused and not silently clipped"
            )
        self.cash[payer] -= amount
        self.cash[payee] += amount
        self.log.append("RENT_PAID", payer=payer, payee=payee, amount=amount)

    def settle_rent(self, target: str | None = None) -> str:
        """Apply the answers to the waiting rent. The first card played decides; none played pays.

        `target` is the seat a played Deflect Rent names. Returns "waiting" when the named seat
        holds a rent card of its own and so gets a window: the rent stays pending until it is
        answered, and `settle_rent()` is called again."""
        pending = self.pending_rent
        if pending is None:
            raise GameError("no rent is waiting")
        if self.table.blocked():
            raise GameError("a seat has not answered yet")
        payer, payee, amount = pending["payer"], pending["payee"], pending["amount"]
        played = [(seat, card) for seat, card, play in self.table.answers(pending["window"]) if play]
        if not played:
            self.pending_rent = None
            self._collect(payer, payee, amount)
            return "deflected" if pending.get("deflected") else "paid"
        seat, card = played[0]
        if card == "ch_deflect_rent":
            if target is None:
                raise GameError("Deflect Rent needs a seat to name; nothing was moved")
            if target not in self.seats or target in (payer, payee):
                raise GameError(f"{target!r} cannot be named: not the payer and not the owner")
            self.hands[seat].remove(card)
            self.log.append("RENT_DEFLECTED", payer=payer, target=target, payee=payee, amount=amount)
            event = {"type": "RENT_OWED", "payer": target, "payee": payee, "amount": amount}
            window = self.table.open_window(event, open_window(event, self.hands, self.cards))
            if window is not None:
                self.pending_rent = {"window": window, "payer": target, "payee": payee,
                                     "amount": amount, "deflected": True}
                return "waiting"
            self.pending_rent = None
            self._collect(target, payee, amount)
            return "deflected"
        if card == "sh_rent_dodge":
            self.log.append("RENT_AVOIDED", payer=payer, payee=payee, amount=amount, card=card)
            outcome = "avoided"
        elif card == "ch_cunning_disguise":
            # CHECK: wording cut on the card picture; see tests/test_cunning_disguise.py
            self.cash[payer] += amount
            self.bank_paid += amount
            self.log.append("RENT_STOLEN", payer=payer, payee=payee, amount=amount, card=card)
            outcome = "stolen"
        elif card == "sb_check_fraud":
            self.cash[payee] += amount
            self.bank_paid += amount
            self.log.append("RENT_PAID_BY_BANK", payee=payee, payer=payer, amount=amount, card=card)
            outcome = "bank_paid"
        else:
            raise GameError(f"the effect of {card!r} is not built yet; nothing was moved")
        self.hands[seat].remove(card)
        self.pending_rent = None
        return outcome
