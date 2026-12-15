"""Dad's lists for the Black Cat and the Fortune Cat, 2026-12-03 1:50 PM (Aria). Run once; keeps a backup and refuses to run twice.

His lists, in his order. Black Cat misfortunes: mortgage your highest property (money to the Pool), damage a property, lose an
Employee or Public Works or Stock, go to Jail, draw a Shady Business card, halve your investment. Fortune Cat fortunes: collect
the whole Pool, enhance a property, draw an Employee/Public Works/Stock of your choice, a Get Out of Jail Free card, draw a
Community Chest card, double your investment. The drawer is the least affected (Dad's 2026-11-28 balance note).
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_cats_2026-12-03.json"

BLACK = ("A cat appears on your square and you pay $50. For one round it wanders. Each other player it crosses rolls a die for a misfortune: "
         "1 mortgage your highest-value property and the mortgage money goes to the Pool; "
         "2 one of your buildings drops a level (no buildings: pay $100 to the Pool); "
         "3 lose one Employee, Public Works or Stock card, picked at random from what you hold (none held: pay $100 to the Pool); "
         "4 go to Jail; 5 draw a Shady Business card; 6 halve your investment (none: nothing happens). "
         "You, who played it, only pay the $50.")
FORTUNE = ("A lucky cat appears on your square and you collect $50. For one round it wanders. Each other player it crosses rolls a die for a fortune: "
           "1 collect everything in the Pool; "
           "2 one of your properties gets a free building level (cannot build: collect $100); "
           "3 draw an Employee, Public Works or Stock card, your choice; "
           "4 take a Get Out of Jail Free card; 5 draw a Community Chest card; "
           "6 double your investment (none: collect $100). "
           "You, who played it, only collect the $50.")
NOTE = ("Dad's lists of 1:50 PM, in his order. The drawer is the least affected, per his 11-28 balance note. Open: what counts as crossing paths; "
        "who rolls the cat; 'damage' and 'enhance' are read here as one building level down or up, which needs the buildings system; "
        "where the Get Out of Jail Free card comes from; the $50 for the Fortune Cat's drawer is Aria's reading of 'least rewarded'.")


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    shutil.copy(path, BACKUP)
    ours = json.loads(path.read_text(encoding="utf-8"))
    by = {c["title"]: c for c in ours}
    for title, rule in (("The Black Cat", BLACK), ("The Fortune Cat", FORTUNE)):
        by[title].update({"rule": rule, "aether": NOTE, "status": "revised 2026-12-03"})
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print("both cats updated")


if __name__ == "__main__":
    main()
