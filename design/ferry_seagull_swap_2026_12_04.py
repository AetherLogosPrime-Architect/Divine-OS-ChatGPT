"""Swap the fries joke for the sign joke on The Fog and the Seagull, 2026-12-04 (Aria). Run once; backup; refuses to run twice.

Dad, 4:45 PM: "i feel like the second seagull joke is better so maybe replace the first one with it, as its the same thing said more clever lol as
there is always a sign that says not to feed them but they help themselves". The fog opening stays; the seagull line becomes the sign line.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_ferry_seagull_swap_2026-12-04.json"
TITLE = "The Fog and the Seagull"
OLD = "You stood outside for the view. The view was fog. A seagull stole your fries and looked you in the eye while doing it."
NEW = "You stood outside for the view. The view was fog. The sign said 'do not feed the seagulls.' You didn't. The seagull fed itself."


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    by = {c["title"]: c for c in ours}
    if TITLE not in by or by[TITLE]["caption"] != OLD:
        raise SystemExit("card not in the expected state")
    shutil.copy(path, BACKUP)
    by[TITLE]["caption"] = NEW
    by[TITLE]["aether"] = "One of three Ferry Tickets (official count 3). Dad swapped the fries line for the sign line, 2026-12-04 4:45 PM."
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print("swapped the seagull line")


if __name__ == "__main__":
    main()
