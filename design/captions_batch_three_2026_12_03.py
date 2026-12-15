"""Caption batch three, numbers 11 to 15 of the 26 Nobody captions, 2026-12-03 5:02 PM (Aria). Dad's picks and his own lines.
Run once; keeps a backup and refuses to run twice.

Laundry Duty: my first try with his tweak (you know better than to ask). Street Dice: my second try (the rules explained once, by a
guy already leaving). The Merger: my first try (the company-wide email). Space Tourist: his own idea (a friend's rocket, TO AGARTHA).
The Understudy is NOT changed: Dad asked for more options, which are in the draft.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_captions_batch_three_2026-12-03.json"
NEW = {
    "Laundry Duty": "Forty-one orange jumpsuits. One is still warm. You know better than to ask.",
    "Street Dice": "The rules were explained once, quickly, by a guy who was already leaving.",
    "The Merger": "The company-wide email said nothing would change for you. Everything changed.",
    "Space Tourist": "Your friend offered you a ride in his rocket. It was only after he shouted \"TO AGARTHA!\" that you knew you had messed up.",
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
