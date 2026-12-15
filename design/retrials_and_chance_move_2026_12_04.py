"""Three more Retrial cards, and the Rent Dodge cards go to Chance, 2026-12-04 (Aria). Run once; backup; refuses to run twice.

Dad, 11:40 AM: "them being in the shenannigans deck doesnt make them shennanigans they may belong in chance", then three
captions of his own for the Retrials, and "for that one it can be special and give you +$100" (the Thompson v. Smith one).
The official RENT DODGE! and Retrial! moved to Chance in build_sheets.py (MOVES); here the two new Rent Dodges change deck
and the three new Retrials are added to Chance.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_retrials_chance_2026-12-04.json"
RETRIAL_RULE = "Held. Pay the Bank $100 and discard all of your pending Court Fees. Keep until needed; play at any time; may be traded or sold."
SPECIAL_RULE = "Held. Discard all of your pending Court Fees, and the Bank pays YOU $100. Keep until needed; play at any time; may be traded or sold."
NEW = [
    ("The Judge Is Thinking About Lunch",
     "You asked for a retrial. The judge looked at the clock, then at you, then at his lunch, then at the clock again, then back at you.",
     RETRIAL_RULE),
    ("The Parking Ticket Defense",
     "You built up an elaborate defense for all of your crimes, and the judge only brought up an old parking ticket.",
     RETRIAL_RULE),
    ("Thompson v. Smith (1930)",
     "You began citing Thompson v. Smith, 154 S.E. 579 (1930). By the end of your trial they were basically paying you to leave.",
     SPECIAL_RULE),
]
MOVE_TO_CHANCE = ["The Dog Ate My Rent", "I Was Just Passing Through"]


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    by = {c["title"]: c for c in ours}
    missing = [t for t in MOVE_TO_CHANCE if t not in by]
    clash = [t for t, _c, _r in NEW if t in by]
    if missing or clash:
        raise SystemExit(f"missing {missing}, already exist {clash}")
    shutil.copy(path, BACKUP)
    for t in MOVE_TO_CHANCE:
        by[t]["deck"] = "Chance"
        by[t]["status"] = "moved to Chance 2026-12-04"
    for title, caption, rule in NEW:
        ours.append({
            "title": title, "caption": caption, "rule": rule, "deck": "Chance", "kind": "held",
            "status": "new 2026-12-04", "source": "Dad's own captions, 2026-12-04 11:40 AM",
            "aether": "Dad: three Retrial-type cards beyond the official one, held, in Chance. Thompson v. Smith is the special one: it pays $100 and costs nothing. Open: the number of Retrials in total against how often Court Fees come up, and whether the +$100 card needs a cap or a rarity.",
        })
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"moved {len(MOVE_TO_CHANCE)} to Chance, added {len(NEW)} Retrials")


if __name__ == "__main__":
    main()
