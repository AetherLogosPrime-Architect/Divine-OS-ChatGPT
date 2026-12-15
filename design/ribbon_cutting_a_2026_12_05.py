"""Ribbon Cutting takes alternative A, 2026-12-05. Run once; backup; refuses twice.

Dad, 12:48 PM: "ribbon cutting A is hilarious.. someone does all the work and someone else steals the credit and applause".
The old line and the other two tries are kept in other_tries.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_ribbon_cutting_a_2026-12-05.json"
TITLE = "Ribbon Cutting"
OLD = "A very large pair of scissors. A very small crowd."
NEW = "Somebody spent all morning hanging the ribbon. The mayor cut it in four seconds and got the applause."
OTHERS = [
    "The mayor cut the ribbon on a building that wasn't finished. The ribbon was the only part that was.",
    "Everyone clapped. The mayor bowed. The building was still scaffolding.",
]


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    card = next(c for c in ours if c["title"] == TITLE)
    if card["caption"] != OLD:
        raise SystemExit("caption not as expected; nothing changed")
    shutil.copy(path, BACKUP)
    card["other_tries"] = card.get("other_tries", []) + [OLD] + OTHERS
    card["caption"] = NEW
    card["status"] = "caption changed 2026-12-05, Dad 12:48 PM picked A; the older line and the other two tries are in other_tries"
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print("Ribbon Cutting caption set")


if __name__ == "__main__":
    main()
