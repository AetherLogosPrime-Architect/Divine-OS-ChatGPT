"""Casino caption: A and C combined, 2026-12-04 (Aria). Run once; backup; refuses to run twice.

Dad, 1:13 PM: "for the casino maybe combine A and C?"
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_casino_caption_2026-12-04.json"
TITLE = "Place du Casino (Monaco), The Roulette Table"
CAPTION = "You walked in with a plan. The wheel had a different one. Red or black? The croupier didn't care. He had seen you coming."


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    by = {c["title"]: c for c in ours}
    if TITLE not in by:
        raise SystemExit("casino card not found")
    shutil.copy(path, BACKUP)
    by[TITLE]["caption"] = CAPTION
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print("casino caption is A and C joined")


if __name__ == "__main__":
    main()
