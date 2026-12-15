"""Caption batch five, numbers 21 to 26, the last of the 26 Nobody captions, 2026-12-03 5:47 PM (Aria). Dad's picks and his edits.
Run once; keeps a backup and refuses to run twice.

Passport Control, The Stock Tip and The Settlement Check: my second, first and second tries as he picked them. The Trading Floor
Tango: the original, but the music sucked (a stock exchange has noise, not music). Free Bus Day: his line (free for who? well for you,
obviously, since nothing is ever free). You Won a New Car!!: my first try with tax changed to maintenance.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_captions_batch_five_2026-12-03.json"
NEW = {
    "Passport Control": "The officer looked at your passport photo for a long time. It was not a compliment.",
    "The Stock Tip": "A man at a barbecue said, \"Trust me.\" This time it was true. He is insufferable about it.",
    "The Settlement Check": "You were part of a lawsuit you do not remember joining. The lawyer remembers you fondly.",
    "The Trading Floor Tango": "Everyone on the floor started dancing. Shares changed hands. The music sucked.",
    "Free Bus Day": "The mayor made all the buses free. Free for who? Well, for you. Obviously.",
    "You Won a New Car!!": "A man with very white teeth pointed at you. There was a curtain. Behind the curtain was a car, and behind the car was the maintenance bill.",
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
    somebody = sum(1 for c in ours if "somebody" in (c.get("caption") or "").lower())
    print(f"rewrote {len(NEW)} captions; captions still using Nobody: {left}; Somebody: {somebody}")


if __name__ == "__main__":
    main()
