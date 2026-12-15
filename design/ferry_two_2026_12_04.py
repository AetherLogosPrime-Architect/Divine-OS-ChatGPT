"""Two of the three Ferry Tickets, 2026-12-04 (Aria). Run once; backup; refuses to run twice.

Dad, 4:36 PM: combine the fog and the seagull ("You stood outside for the view. The view was fog. A seagull stole your fries and looked you in the
eye while doing it."), and the line joke with a "priceless" style ending, "timeless" ("The ferry takes twenty minutes. The line to get on takes two
hours.. realizing half-way you left all your belongings in your car.. timeless"). The third caption (three copies) waits for new tries.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_ferry_two_2026-12-04.json"
RULE = "Held: keep until needed (or expired); play on your turn instead of rolling: advance to any Harbor. Do not pay rent."
CARDS = [
    ("Timeless", "The ferry takes twenty minutes. The line to get on takes two hours. Realizing halfway across that you left all your belongings in the car: timeless."),
    ("The Fog and the Seagull", "You stood outside for the view. The view was fog. A seagull stole your fries and looked you in the eye while doing it."),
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
            "status": "new 2026-12-04", "source": "Dad 2026-12-04 4:36 PM",
            "aether": "One of three Ferry Tickets (official count 3); the third waits on a new caption.",
        })
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"added {len(CARDS)} Ferry Tickets")


if __name__ == "__main__":
    main()
