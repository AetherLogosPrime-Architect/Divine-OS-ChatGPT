"""The two Private Jet cards, 2026-12-04 (Aria). Run once; backup; refuses to run twice.

Dad, 2:51 PM: picked A and B ("A and B lol ... since you also like B well go B"): the belt, and the hot towel. Official count was 3 copies,
trimmed to 2 ("remove one private jet"). Held, rare, and the effect is the official card's: advance to any Airport or Harbor, take an
additional turn after moving, no rent, can be combined with other vouchers.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_private_jets_2026-12-04.json"
RULE = ("Held: keep until needed (or expired); play on your turn instead of rolling: advance to any Airport or Harbor and take an additional turn "
        "after moving. Do not pay rent. Can be combined with other vouchers.")
CARDS = [
    ("The Belt Nobody Asked For", "For the first time in your life, nobody asked you to take off your belt. You took it off anyway, out of habit."),
    ("The Hot Towel", "A man in a vest handed you a hot towel. You did not know what it was for. You held it for the entire flight."),
]


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    have = {c["title"] for c in ours}
    clash = [t for t, _c in CARDS if t in have]
    if clash:
        raise SystemExit(f"already exist: {clash}")
    shutil.copy(path, BACKUP)
    for title, caption in CARDS:
        ours.append({
            "title": title, "caption": caption, "rule": RULE, "deck": "Travel Voucher", "kind": "held", "copies": 1,
            "status": "new 2026-12-04", "source": "Dad 2026-12-04 2:51 PM",
            "aether": "A Private Jet (2 copies after Dad's trim from 3; official card). Held, rare. Voice: a normal person meeting luxury for the first time.",
        })
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"added {len(CARDS)} Private Jet cards")


if __name__ == "__main__":
    main()
