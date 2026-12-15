"""Dad's caption rulings, 2026-12-03 4:15 PM (Aria). Run once; keeps a backup and refuses to run twice.

The Squeeze stays called The Squeeze and its caption is about hitting the lottery, with the 42 new voice messages from people you have
not heard from in years, and the IRS. Haunted House says something is here and it does not like your face. The opinions joke moves to
the Black Cat: it does what it wants, has opinions, and does not care much for yours.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_captions_squeeze_haunted_cat_2026-12-03.json"
NEW = {
    "The Squeeze": "You hit the lottery. You now have 42 new voice messages from people you have not heard from in years, and the IRS.",
    "Haunted House": "Something is here. It does not like your face.",
    "The Black Cat": "It does what it wants. It has opinions, and it does not care much for yours.",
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
    by["The Squeeze"]["aether"] = "Dad 4:15 PM: keeps the title The Squeeze; the title question is closed. Does 'all the players' on a 5 include you?"
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"rewrote {len(NEW)} captions")


if __name__ == "__main__":
    main()
