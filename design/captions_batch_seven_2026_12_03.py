"""Caption batch seven, five of the six weak "Somebody" captions, 2026-12-03 6:16 PM (Aria). Dad's picks and his own wording.
Run once; keeps a backup and refuses to run twice.

Guess Who is NOT changed: Dad said it needs redoing because it is hard to enforce; options are offered in the draft.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_captions_batch_seven_2026-12-03.json"
NEW = {
    "File Sorting": "The warden's records say you are someone else. That someone else is apparently very dangerous.",
    "Bus Boy": "One customer tipped you a nail file and winked. He has been in here for six years.",
    "Double Agent": "They were not expecting the double-cross any more than you were.",
    "The Whistleblower": "You sent it anonymously. From your work email. With your name in the signature.",
    "Via del Corso (Rome), The Race": "Horses, no riders, straight down the street. And you bet it all on a horse named \"Old Unreliable\".",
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
    somebody = sum(1 for c in ours if "somebody" in (c.get("caption") or "").lower())
    print(f"rewrote {len(NEW)} captions; captions still using Somebody: {somebody}")


if __name__ == "__main__":
    main()
