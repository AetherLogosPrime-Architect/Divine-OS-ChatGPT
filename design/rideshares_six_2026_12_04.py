"""The six Rideshare cards, 2026-12-04 (Aria). Run once; backup; refuses to run twice.

Dad, 3:20 PM: two of the six are held, one of each type (one back, one ahead), the other four forced (two back, two ahead).
Held back: his joined version of Turn Around. Held ahead: "Step On It" with his edit. Forced back: the better offer (the driver forgot you
were in the cab) and the missed exit ("The meter did not care"). Forced ahead: the two he loved, with "The driver asked" before Kevin.
The first forced-ahead title would have been "Surge Pricing" but that name is already a Shady Business card, so it is "The Route the App
Did Not Recommend". The premium-car running joke is not saved yet (it is waiting on where it goes).
The forced rule is Aria's reading, to confirm: drawn and played at once, roll a die, move that many spaces, on a 6 the driver is lost and
you stay put.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_rideshares_2026-12-04.json"
HELD = "Held: keep until needed (or expired); play on your turn instead of rolling: move {d} up to 5 spaces. Can be combined with other vouchers."
FORCED = "Forced: drawn and played at once, not kept. Roll a die and move {d} that many spaces; on a 6 the driver is lost and you stay put."
CARDS = [
    ("Turn Around", "You got in the car, remembered you hate where you're going, and asked him to turn around. The driver was a gentleman about it.", HELD.format(d="back"), "held"),
    ("Step On It", "You said 'step on it.' He did not step on it. He looked at you in the mirror disapprovingly and drove the speed limit.", HELD.format(d="ahead"), "held"),
    ("The Better Offer", "The driver got another ride offer and forgot you were in the cab. He turned around to pick up the other passenger. You are now moving backward.", FORCED.format(d="back"), "travel"),
    ("The Meter Did Not Care", "The driver missed the exit and took the next one, a long way back. The meter did not care.", FORCED.format(d="back"), "travel"),
    ("The Route the App Did Not Recommend", "The app said two minutes away. The driver took a route the app did not recommend. You arrived early and a little afraid.", FORCED.format(d="ahead"), "travel"),
    ("Are You Kevin?", "The driver asked, 'Are you Kevin?' You said 'sure.' You are Kevin now. Kevin is ahead.", FORCED.format(d="ahead"), "travel"),
]


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    have = {c["title"] for c in ours}
    clash = [t for t, _c, _r, _k in CARDS if t in have]
    if clash:
        raise SystemExit(f"already exist: {clash}")
    shutil.copy(path, BACKUP)
    for title, caption, rule, kind in CARDS:
        ours.append({
            "title": title, "caption": caption, "rule": rule, "deck": "Travel Voucher", "kind": kind, "copies": 1,
            "status": "new 2026-12-04", "source": "Dad 2026-12-04 3:20 PM",
            "aether": "One of six Rideshares (3 back, 3 ahead): two held, one of each direction, four forced (Dad). The forced rule (roll a die, move that many, a 6 means you stay put) is Aria's reading and not confirmed.",
        })
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"added {len(CARDS)} Rideshares")


if __name__ == "__main__":
    main()
