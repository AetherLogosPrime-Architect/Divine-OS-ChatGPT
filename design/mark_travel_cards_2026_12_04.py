"""Mark the travel-type cards we made as kind "travel", 2026-12-04 (Aria). Run once; backup; refuses to run twice.

Dad, 12:01 PM: "just mark all the travel type cards we made as travel and we can go over the travel vouchers as it has 48
cards but we can always add more". A travel card here is one whose main action is a move you are taken on, drawn and played
at once (not held). All nine were "play_now" already, so nothing is lost; the deck they sit in does not change.
Left out on purpose, and told to Dad: the Stock Exchange advance cards (stock cards), the place cards (they act on a square),
and the items (Taxi, Teleporter, Car), which are things you buy.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_travel_kind_2026-12-04.json"
TRAVEL = [
    "Cake Day",
    "Wild Card Wednesday",
    "Passport Control",
    "The Rubber Ducks",
    "The Investment Police",
    "Between Eight and Five",
    "Treasure in the Trash",
    "The Squeeze",
    "Rung Too Hard",
]


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    by = {c["title"]: c for c in ours}
    missing = [t for t in TRAVEL if t not in by]
    if missing:
        raise SystemExit(f"cards not found: {missing}")
    shutil.copy(path, BACKUP)
    for t in TRAVEL:
        by[t]["kind"] = "travel"
        by[t]["status"] = "marked travel 2026-12-04"
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"marked {len(TRAVEL)} cards as travel")


if __name__ == "__main__":
    main()
