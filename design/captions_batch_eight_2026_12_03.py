"""Caption batch eight, 2026-12-03 6:21 PM (Aria). Dad's fix to Bus Boy: the file comes from another prisoner, since you are in prison.
Run once; keeps a backup and refuses to run twice.

Guess Who is NOT changed yet: Dad says the card should be replaced completely (a player cannot choose a card kind without a list, and
held cards are mostly visible anyway). Replacement options are in the draft, waiting for his pick.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_captions_batch_eight_2026-12-03.json"
NEW = {
    "Bus Boy": "Another prisoner slid you a nail file and winked. He has been in here for six years.",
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
    print(f"rewrote {len(NEW)} caption")


if __name__ == "__main__":
    main()
