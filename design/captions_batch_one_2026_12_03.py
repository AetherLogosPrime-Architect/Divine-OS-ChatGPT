"""Caption batch one, the first five of the 26 Nobody captions, 2026-12-03 4:31 PM (Aria). Dad picked each line.
Run once; keeps a backup and refuses to run twice.

Squatters: hung curtains. Speed Bump: the coffee. Wrong Way Sign: the sign that points back the way you came (the second try; it is an
actual sign, not a GPS). Road Works: the first try plus Dad's twist, the other sign says STOP. Plot Twist: keeps its original Nobody line.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_captions_batch_one_2026-12-03.json"
NEW = {
    "Squatters": "They hung curtains. In the eyes of the law, that is practically a deed.",
    "Speed Bump": "The sign said slow down. Your coffee did not read it.",
    "Wrong Way Sign": "The sign points back the way you came. The sign has been very clear about this.",
    "Road Works": "Six men are watching one man dig. A sign says DETOUR and points at another sign. The other sign says STOP.",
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
