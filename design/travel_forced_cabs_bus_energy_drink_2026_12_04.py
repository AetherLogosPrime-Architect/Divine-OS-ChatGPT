"""Forced cabs, forced buses and the Energy Drink item, 2026-12-04 (Aria). Run once; backup; refuses to run twice.

Dad, 1:36 PM: cabs stay in the game, "they just are not held, only the item versions so cabs can be more chaotic vs controlled";
the expiring vouchers become forced rides. 1:38 PM: the voice follows who is in charge (forced = the world does it to you; held =
you did it). 1:44 PM: "i love all of these" and the Energy Drink caption changes to "And for a brief moment, you could hear colors".
Official copy counts (Pyramid Scheme edition): each of the six cab cards x3, the Bus Ticket that makes every other voucher expire x3.
These are the forced versions. The Rideshare split (some forced, some held) and the other vouchers are not done yet.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_travel_forced_2026-12-04.json"
FORCED = "Forced: drawn and played at once, not kept. "
CABS = [
    ("The Cab Said Whoops", "The driver said 'whoops.' He did not elaborate.", "Move back 1 space."),
    ("The Coffee Cab", "The cab lurched forward. Your coffee ended up in your lap.", "Move ahead 1 space."),
    ("The Wrong Shortcut", "The driver said he knew a shortcut. It was behind you.", "Move back 2 spaces."),
    ("Meter Running", "The meter is running, and so is the cab. Hold on.", "Move ahead 2 spaces."),
    ("The Scenic Route", "The cab went the wrong way for three blocks and called it 'scenic.'", "Move back 3 spaces."),
    ("Three Turns You Didn't Ask For", "He took three turns you didn't ask for. Somehow you're ahead.", "Move ahead 3 spaces."),
]
BUSES = [
    ("The Sleepy Bus", "You fell asleep on the bus. You woke up somewhere new, and that's all the information you'll get."),
    ("The Bus Does What It Wants", "The bus did not stop where you asked. The bus does what it wants."),
    ("Last Stop", "Last stop. Everyone off. You were the only one on, and you got off anyway."),
]
BUS_RULE = FORCED + "Move forward to any space on this side of the board. (Replaces the Bus Ticket that made every other voucher expire.)"
ENERGY = {
    "title": "Energy Drink",
    "caption": "You chose to drink it. And for a brief moment, you could hear colors.",
    "rule": "One-use item, $100 (placeholder; Aether balances it): add 2 to your next roll. You choose when to drink it.",
    "deck": "unassigned", "kind": "other", "status": "new 2026-12-04", "source": "Dad 2026-12-04 1:31 PM",
    "aether": "Dad's idea: dice items in the item pile, the held, controlled version of what the cab does by chance. Open: price, the size of the bonus, and other dice items (Aria suggested a Double Espresso that adds an extra die, and a Rabbit's Foot that lets you reroll once).",
}


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    have = {c["title"] for c in ours}
    wanted = [t for t, _c, _r in CABS] + [t for t, _c in BUSES] + [ENERGY["title"]]
    clash = [t for t in wanted if t in have]
    if clash:
        raise SystemExit(f"already exist: {clash}")
    shutil.copy(path, BACKUP)
    for title, caption, move in CABS:
        ours.append({
            "title": title, "caption": caption, "rule": FORCED + move, "deck": "Travel Voucher", "kind": "travel",
            "copies": 3, "status": "new 2026-12-04", "source": "Dad 2026-12-04 1:36 PM",
            "aether": "Forced version of a Free Cab Fare (the official card is held and can be combined; there are 3 of each of the six). Dad: cabs stay in the game but are not held, so they are the chaotic version; the held, controlled version is the item pile. Open: whether a few special held cabs are kept, and how the combine rule works for forced cards.",
        })
    for title, caption in BUSES:
        ours.append({
            "title": title, "caption": caption, "rule": BUS_RULE, "deck": "Travel Voucher", "kind": "travel",
            "copies": 1, "status": "new 2026-12-04", "source": "Dad 2026-12-04 1:36 PM",
            "aether": "Replaces the three Bus Tickets that made every other voucher expire (one card each, three captions). Dad: remove the expiring ones and make the ride forced. Reading to confirm: forced means you must use it at once, and you still choose the space.",
        })
    ours.append(ENERGY)
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"added {len(CABS)} forced cabs, {len(BUSES)} forced buses and the Energy Drink")


if __name__ == "__main__":
    main()
