"""Dad's follow-ups on The Shakedown and Bad Reference, 2026-12-03 6:42 PM (Aria). Run once; keeps a backup and refuses to run twice.

Bad Reference follows the player: it is the NEXT property the rival buys, period; and the next time the user lands on that property
they owe double its rent, whatever stands on it by then (bare rent, houses, a hotel), so it can swing either way: get away with it, or
get paid back in full. The Shakedown's amount per building needs balancing: flagged for Aether, not guessed.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_shady_three_fixes_2026-12-03.json"


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    by = {c["title"]: c for c in ours}
    missing = [t for t in ("The Shakedown", "Bad Reference") if t not in by]
    if missing:
        raise SystemExit(f"cards not found: {missing}")
    shutil.copy(path, BACKUP)
    by["Bad Reference"]["rule"] = (
        "Choose a rival. The next property they buy, whenever that is, costs double. The next time you land on that property, "
        "you owe double its rent, whatever stands on it by then: bare rent, houses or a hotel."
    )
    by["Bad Reference"]["aether"] = (
        "Dad 6:42 PM: the curse follows the player to their next purchase, and the double rent on the user swings with what is built "
        "there by then (get away with it, or get paid back in full). Open: does the double rent apply once or every landing, and what if "
        "the rival buys nothing."
    )
    by["The Shakedown"]["aether"] = (
        "Dad 6:42 PM: the amount per building needs balancing. The total is each building's house cost added up; a hotel or skyscraper "
        "can make it large, so Aether decides whether to cap or scale it. The 1-2 chance of being caught and the court costs are Aria's "
        "placeholders."
    )
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print("Bad Reference rewritten; Shakedown note updated")


if __name__ == "__main__":
    main()
