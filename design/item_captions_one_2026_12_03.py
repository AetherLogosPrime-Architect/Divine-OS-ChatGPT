"""Captions for the first five shop items, 2026-12-03 11:24 PM (Aria). Dad's picks and his own Teleporter line.
Run once; keeps a backup and refuses to run twice.

Gun: both tries combined. Pickpocket: the second. Hammer: the second. Teleporter: his own idea. Taxi: both tries combined.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_item_captions_one_2026-12-03.json"
NEW = {
    "Gun": "You brought a gun to a board game. It was, in fairness, a very serious board game. The ambulance dropped him in a back alley. He is fine. He is also a little lost.",
    "Pickpocket": "You apologized three times for bumping into him. It was part of the technique.",
    "Hammer": "For people who have heard no and would like a second opinion.",
    "Teleporter": "You asked Scotty to beam you up, but you reached McCoy, who is a doctor, not a magician.",
    "Taxi": "The meter is running. It was running before you got in. \"Where to?\" \"Anywhere.\" \"That will be a hundred dollars.\"",
}


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    by = {c["title"]: c for c in ours}
    missing = [t for t in NEW if t not in by]
    if missing:
        raise SystemExit(f"cards not found: {missing}")
    shutil.copy(path, BACKUP)
    for title, caption in NEW.items():
        by[title]["caption"] = caption
        by[title]["status"] = "revised 2026-12-03"
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"captioned {len(NEW)} items")


if __name__ == "__main__":
    main()
