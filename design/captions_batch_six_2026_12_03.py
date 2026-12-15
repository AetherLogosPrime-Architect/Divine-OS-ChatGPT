"""Caption batch six, the three I flagged as still needing work, 2026-12-03 5:58 PM (Aria). Dad's own wording.
Run once; keeps a backup and refuses to run twice.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_captions_batch_six_2026-12-03.json"
NEW = {
    "The Laundry Cart": "The cart rolls out every Tuesday. It is heavier than it should be, and I swear it farted.",
    "The Pool Party": "A man did a cannonball. The Pool overflowed. The party was over.",
    "Daylight Savings": "Spring forward, fall back. The microwave still says 12:00.",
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
