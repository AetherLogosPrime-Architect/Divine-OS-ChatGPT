"""South Street's roll of 6, 2026-12-05 (Aria). Run once; backup; refuses to run twice.

Dad, 11:05 AM: the applause makes the other players split the rent with you, the roller included, "so if there is 5 players
total and rent was $1000 everyone would chip in 200 including the roller". Aria's reading: the owner's own share is free (he
cannot pay himself), so the owner collects the other players' shares.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_south_street_six_2026-12-05.json"
TITLE = "South Street (Philadelphia), The Cheesesteak Line"
OLD = "On a 6 you order like a local, no rent is due, the line applauds, and every other player pays you $25."
NEW = ("On a 6 you order like a local and the line applauds: the rent is split equally among all players, you included, "
       "and the owner's own share is free. Each of the others pays the owner their share.")


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    card = next(c for c in ours if c["title"] == TITLE)
    if OLD not in card["rule"]:
        raise SystemExit("rule text not as expected; not changing anything")
    shutil.copy(path, BACKUP)
    card["rule"] = card["rule"].replace(OLD, NEW)
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print("South Street rule changed")


if __name__ == "__main__":
    main()
