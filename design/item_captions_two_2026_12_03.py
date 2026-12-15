"""Captions for the Car and the Sports Car, 2026-12-03 11:28 PM (Aria). Dad's picks. Run once; keeps a backup; refuses to run twice.

Car: both tries combined, with the Tuesdays part removed (he said it makes no sense). Sports Car: both tries combined.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_item_captions_two_2026-12-03.json"
NEW = {
    "Car": "It has a name, a smell, and a noise. The dealer called it \"pre-loved.\" It has been loved a great deal.",
    "Sports Car": "It goes from zero to regret in four seconds. The salesman said \"toys for big boys.\" The loan said something else.",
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
