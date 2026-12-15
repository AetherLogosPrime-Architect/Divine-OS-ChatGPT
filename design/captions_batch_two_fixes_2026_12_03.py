"""Two fixes to batch two, 2026-12-03 4:51 PM (Aria). Run once; keeps a backup and refuses to run twice.

The Escape Artist: Dad's line from an old Bugs Bunny cartoon with Mugsy. Buried Treasure: he liked the hidden-cache direction but
wanted the location obscure to the point of absurdity, without the logbook and pencil; the line is Aria's try.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_captions_batch_two_fixes_2026-12-03.json"
NEW = {
    "The Escape Artist": "Nobody knows how you dun' it, but they knows you dun' it.",
    "Buried Treasure": "The map says it is under the big tree. It is a forest of big trees. The forest is on an island. The island is on another map.",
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
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    left = sum(1 for c in ours if "nobody" in (c.get("caption") or "").lower())
    print(f"rewrote {len(NEW)} captions; captions still using Nobody: {left}")


if __name__ == "__main__":
    main()
