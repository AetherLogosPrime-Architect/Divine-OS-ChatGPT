"""Reaction windows: at an event, ask only the seats holding a card that could answer it.

The two-reason wait ("something is addressed to me") generalised. A seat that holds nothing that
fits the event is never asked and never waited on; that skip rule is what keeps a long game from
doubling in length. The data is Aria's held-card file (`data/held_cards.json`, the mod's cards as
read from the pictures): each card names the trigger it reacts to, in the HOLDER'S view.

An event is described neutrally (who paid, who drew, who is targeted) and each seat sees it from
its own side. The mapping from a neutral event to the triggers each seat sees is the table below;
an event kind the table does not know is refused loudly, never silently ignored (a window that
quietly never opens is the failure this exists to prevent).

Only reactions open a window. A card kind "own_turn" is played on the holder's own turn and a
"modifier" is played now and waits for a later event; neither stops the table to ask.

Not here yet, named plainly: the timing prose in the file's `when` field (it is for people), the
effects themselves (a window only ASKS; applying a card is the next piece), the wait itself (the
table holding an open ask until the seat answers), and Community Chest, Employee, Public Works,
Inmate, Odd Jobs, Pyramid Scheme, Roll Three and Travel Voucher cards, which Aria has not read yet.
"""

import json
from dataclasses import dataclass
from pathlib import Path


# The triggers this opener can open a window for. The file names more (see the test that pins the
# difference); a card whose only trigger is not here is never asked about, which is a known gap.
MAPPED_TRIGGERS = (
    "RENT_OWED_BY_ME",
    "RENT_OWED_TO_ME",
    "CARD_DRAWN",
    "CARD_TARGETS_SEAT",
    "JUST_SAY_NO_PLAYED",
    "ABOUT_TO_BE_SENT_TO_JAIL",
    "AUCTION_OPENS",
    "OTHER_SEAT_MOVEMENT_RESOLVING",
    "TAX_SPACE_LANDED",
    "MONEY_ABOUT_TO_BE_LOST",
)

# A forced payment of money out of a seat's cash, whatever the reason, is one event kind with a
# reason (Aria 2026-11-28, from Fatal Heart Attack's own text). A voluntary spend (a purchase, a bid,
# an investment) is not: the seat chose it and nothing is about to be lost.
PAYMENT_REASONS = ("fine", "court_fee", "card", "toll", "other")

# When a seat holds more than one card that answers an event, the narrower one is asked first (it
# keeps the money and the position); the general money card is last. Aria's default, for Dad to rule.
_GENERAL_LAST = "MONEY_ABOUT_TO_BE_LOST"


@dataclass(frozen=True)
class Ask:
    seat: str
    card: str
    trigger: str


def load_held_cards(path) -> dict:
    """The held-card file as {card id: card}."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return {card["id"]: card for card in data["cards"]}


def _perspectives(event: dict, seats: list) -> dict:
    """For one neutral event, the triggers each seat sees it as: {seat: [trigger, ...]}."""
    kind = event["type"]
    seen: dict = {seat: [] for seat in seats}

    def add(seat, trigger):
        if seat in seen:
            seen[seat].append(trigger)

    if kind == "RENT_OWED":
        add(event["payer"], "RENT_OWED_BY_ME")
        add(event["payer"], "MONEY_ABOUT_TO_BE_LOST")
        add(event["payee"], "RENT_OWED_TO_ME")
    elif kind == "TAX_DUE":
        add(event["seat"], "TAX_SPACE_LANDED")
        add(event["seat"], "MONEY_ABOUT_TO_BE_LOST")
    elif kind == "PAYMENT_DUE":
        if event.get("reason") not in PAYMENT_REASONS:
            raise ValueError(f"a payment due needs a reason from {PAYMENT_REASONS}")
        add(event["payer"], "MONEY_ABOUT_TO_BE_LOST")
    elif kind == "CARD_DRAWN":
        add(event["seat"], "CARD_DRAWN")
    elif kind == "CARD_PLAYED":
        targets = event.get("targets", [])
        if len(targets) == 1:
            add(targets[0], "CARD_TARGETS_SEAT")
    elif kind == "JUST_SAY_NO_PLAYED":
        add(event["against"], "JUST_SAY_NO_PLAYED")
    elif kind == "SENT_TO_JAIL_PENDING":
        add(event["seat"], "ABOUT_TO_BE_SENT_TO_JAIL")
    elif kind == "AUCTION_OPENS":
        for seat in seats:
            add(seat, "AUCTION_OPENS")
    elif kind == "MOVEMENT_RESOLVING":
        for seat in seats:
            if seat != event["seat"]:
                add(seat, "OTHER_SEAT_MOVEMENT_RESOLVING")
    else:
        raise ValueError(f"the table does not know the event {kind!r}")
    return seen


def open_window(event: dict, hands: dict, cards: dict) -> list:
    """The seats to ask at this event, each with the card that fits. Empty means: nobody waits."""
    seen = _perspectives(event, list(hands))
    asks: list = []
    for seat, held in hands.items():
        asked_cards: set = set()
        for card_id in held:
            if card_id not in cards:
                raise ValueError(f"{seat} holds {card_id!r}, which the held-card file does not know")
            card = cards[card_id]
            if card["kind"] != "reaction" or card_id in asked_cards:
                continue
            for trigger in seen[seat]:
                if trigger in (card["reacts_to"] or []):
                    asks.append(Ask(seat, card_id, trigger))
                    asked_cards.add(card_id)
                    break
    # Narrower cards first within a seat; the general money card is offered last. Stable, so the
    # order of the seats and of equally specific cards is the order they were given.
    asks.sort(key=lambda ask: ask.trigger == _GENERAL_LAST)
    return asks
