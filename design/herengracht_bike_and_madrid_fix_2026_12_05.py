"""Herengracht gains-or-loses a bike, and Madrid's waiter is in an open place, 2026-12-05 (Aria). Run once; backup; refuses twice.

Dad, 11:50 AM: Herengracht: one dice option is fishing one out for yourself, or keep it: if you have a bike you lose it, if not you gain one.
Madrid: "how can a waiter tell you anything if the place is closed?" The restaurant is open (the bar is), the kitchen is not serving dinner yet.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_herengracht_bike_madrid_fix_2026-12-05.json"
HEREN_TITLE = "Herengracht (Amsterdam), The Bicycle"
HEREN_NEW = ("Advance as normal; roll a die. On 1-4 the canal takes its due: if you hold a Bike it goes in and back to its pile; "
             "if you hold none, you hook one out of the canal and keep it. On 5-6 you spot the best-looking bike down there and fish it out for yourself: "
             "take a Bike, and if you already hold one, sell the second for $50.")
MADRID_TITLE = "Calle de Alcalá (Madrid), The Late Dinner"
MADRID_OLD = "You asked for a table at seven. The waiter said dinner starts at ten and asked if you were feeling alright."
MADRID_NEW = "You asked for dinner at seven. The waiter said the kitchen opens at ten and asked if you were feeling alright."


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    by = {c["title"]: c for c in ours}
    if by[MADRID_TITLE]["caption"] != MADRID_OLD:
        raise SystemExit("Madrid caption not as expected; nothing changed")
    shutil.copy(path, BACKUP)
    by[HEREN_TITLE]["rule"] = HEREN_NEW
    by[HEREN_TITLE]["status"] = "changed 2026-12-05, Dad 11:50 AM: lose a bike if you hold one, gain one if you hold none; a 5-6 fishes one out for yourself"
    by[MADRID_TITLE]["caption"] = MADRID_NEW
    by[MADRID_TITLE]["status"] = "new 2026-12-05, caption open: Dad 11:50 AM: a closed place has no waiter, so the place is open and the kitchen is not"
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print("Herengracht and Madrid changed")


if __name__ == "__main__":
    main()
