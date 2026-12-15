"""Caption batch two, numbers 6 to 10 of the 26 Nobody captions, 2026-12-03 4:45 PM (Aria). Dad's picks and his own lines.
Run once; keeps a backup and refuses to run twice.

Escape Artist: his tweak (gets away with it, and he gets away with it). Counter-Offer: his rewrite of the second try (dinner, the
waiter, the check, now you own a property). Buried Treasure: he asked for the real-life hidden caches seen online (geocaching); the
line is Aria's first try, for him to confirm. The Rumour Mill: his line. The Tattoo Gun: his line, NO REGERTS.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_captions_batch_two_2026-12-03.json"
NEW = {
    "The Escape Artist": "Nobody knows how he gets away with it. He does not know either. But he gets away with it.",
    "Counter-Offer": "You came for dinner. You signaled the waiter for the check. Now you apparently own a property.",
    "Buried Treasure": "The coordinates were posted online. It is a tub under a rock with a pencil, a logbook and five hundred dollars.",
    "The Rumour Mill": "It started with a game of telephone, it ended with a tame xylophone.",
    "The Tattoo Gun": "NO REGERTS",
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
