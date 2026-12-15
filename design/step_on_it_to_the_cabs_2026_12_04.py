"""Park "Step On It" for the cabs, 2026-12-04 (Aria). Run once; backup; refuses to run twice.

Dad, 3:43 PM: "i think step on it should be a cab caption so we can look back over them after". The Rideshare is now the shared ride
(passengers can pay to tag along), so the held-ahead Rideshare card loses its caption until it is rewritten with passengers in the car;
the Step On It caption is kept on the card's note and in the draft, as a cab caption to place when the cabs are gone through.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_step_on_it_to_cabs_2026-12-04.json"
OLD_TITLE = "Step On It"
NEW_TITLE = "The Held Rideshare, Ahead"
PARKED = "You said 'step on it.' He did not step on it. He looked at you in the mirror disapprovingly and drove the speed limit."


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    by = {c["title"]: c for c in ours}
    if OLD_TITLE not in by or NEW_TITLE in by:
        raise SystemExit("card missing or already renamed")
    shutil.copy(path, BACKUP)
    c = by[OLD_TITLE]
    assert c["caption"] == PARKED
    c["title"] = NEW_TITLE
    c["caption"] = "(to be rewritten with passengers in the car)"
    c["aether"] = (c.get("aether", "") + " PARKED for the cabs, Dad's pick 2026-12-04: \"" + PARKED + "\" (a cab caption to place when the cabs are gone through).").strip()
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print("Step On It parked; the held-ahead Rideshare awaits a passenger caption")


if __name__ == "__main__":
    main()
