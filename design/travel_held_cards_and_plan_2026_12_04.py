"""Held cabs and held buses, trimmed copy counts, and the voucher plan, 2026-12-04 (Aria). Run once; backup; refuses to run twice.

Dad, 2:07 PM and 2:18 PM: 16 cabs (4 held, 12 forced), 12 buses (3 held, 9 forced), Rideshares stay at six (3 back, 3 ahead; the
expiring one becomes another ahead), Transit Tokens half and half (3 held; 3 forced at the next crossing, where you still choose the
way), and remove one Private Jet and one Greyhound. Captions: Ahead 3 held gets the finger and the "go back" lines, Back 3 held gets
the stove and the good-seats line (his version "...it still arrived with normal seats.."), and all three held bus captions stand.
The 58-card total and the place-card room (100 minus 58 = 42) are written to data/travel_voucher_plan_2026-12-04.json.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_travel_held_2026-12-04.json"
PLAN = DATA / "travel_voucher_plan_2026-12-04.json"
HELD_RULE = "Held: keep until needed (or expired); play on your turn instead of rolling: "
FORCED_COPIES = {
    "The Cab Said Whoops": 2, "The Coffee Cab": 2, "The Wrong Shortcut": 3, "Meter Running": 3,
    "The Scenic Route": 1, "Three Turns You Didn't Ask For": 1,
    "The Sleepy Bus": 3, "The Bus Does What It Wants": 3, "Last Stop": 3,
}
HELD = [
    ("Flagged It Down", "You raised one finger and the cab stopped. You have never felt more powerful.", "move ahead 3 spaces."),
    ("Go Back? Maybe.", "You told the driver 'go back.' He asked if you were sure. You were not.", "move ahead 3 spaces."),
    ("The Stove", "You remembered you left the stove on. You are not sure you own a stove.", "move back 3 spaces."),
    ("The Good Seats", "You paid extra for the cab with the good seats. It still arrived with normal seats.", "move back 3 spaces."),
    ("The Right Bus", "You waited for the right bus. It came, and it was the right one. You do not know what to do with that.", "move forward to any space on this side of the board."),
    ("Exact Change", "You paid the exact change and stood at the front like a person who knows what they're doing.", "move forward to any space on this side of the board."),
    ("On Purpose", "You rode the bus on purpose. Nobody has ever done that.", "move forward to any space on this side of the board."),
]
PLAN_DATA = {
    "edition": "Pyramid Scheme (60 vouchers plus 6 Rideshares, 66 in all); per-kind counts from assets_original/Duplicate Cards Pyramid Scheme.txt",
    "decided_by": "Dad, 2026-12-04, 2:01 PM to 2:18 PM (the arithmetic is Aria's; Dad first counted 64)",
    "cabs": {"total": 16, "held": 4, "forced": 12, "was": 18, "note": "held: two Ahead 3 and two Back 3; forced: Ahead 3 x1, Back 3 x1, Ahead 2 x3, Back 2 x3, Ahead 1 x2, Back 1 x2"},
    "buses": {"total": 12, "held": 3, "forced": 9, "was": "13 Bus Tickets plus 3 that made every other voucher expire"},
    "rideshares": {"total": 6, "back": 3, "ahead": 3, "note": "the expiring Rideshare becomes a third Ahead; whether some are forced and some held is still open"},
    "transit_tokens": {"total": 6, "held": 3, "forced_at_next_crossing": 3, "note": "forced ones go off at the next crossing; you still choose which way to go or to go straight, but not when it happens"},
    "bridge_crossing": 5, "plane_ticket": 3, "ferry_ticket": 3, "greyhound": {"total": 2, "was": 3}, "private_jet": {"total": 2, "was": 3}, "monorail_pass": 3,
    "total_vouchers": 58,
    "deck_ceiling": 100,
    "room_for_place_cards": 42,
    "expiring_vouchers": "removed: the Bus Tickets and the Rideshare that made every other voucher expire become forced rides",
}


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    by = {c["title"]: c for c in ours}
    missing = [t for t in FORCED_COPIES if t not in by]
    clash = [t for t, _c, _r in HELD if t in by]
    if missing or clash:
        raise SystemExit(f"missing {missing}; already exist {clash}")
    total = sum(PLAN_DATA[k]["total"] for k in ("cabs", "buses", "rideshares", "transit_tokens", "greyhound", "private_jet")) \
        + PLAN_DATA["bridge_crossing"] + PLAN_DATA["plane_ticket"] + PLAN_DATA["ferry_ticket"] + PLAN_DATA["monorail_pass"]
    if total != PLAN_DATA["total_vouchers"]:
        raise SystemExit(f"plan adds to {total}, not {PLAN_DATA['total_vouchers']}")
    shutil.copy(path, BACKUP)
    for t, n in FORCED_COPIES.items():
        by[t]["copies"] = n
    for title, caption, move in HELD:
        ours.append({
            "title": title, "caption": caption, "rule": HELD_RULE + move, "deck": "Travel Voucher", "kind": "held",
            "copies": 1, "status": "new 2026-12-04", "source": "Dad 2026-12-04 2:07 PM and 2:18 PM",
            "aether": "Held (controlled) version in the Travel Voucher deck, rarer than the forced ones: 4 of 16 cabs and 3 of 12 buses are held. Voice: the player chose it.",
        })
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    PLAN.write_text(json.dumps(PLAN_DATA, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"added {len(HELD)} held cards, set copies on {len(FORCED_COPIES)} forced cards, plan totals {total}")


if __name__ == "__main__":
    main()
