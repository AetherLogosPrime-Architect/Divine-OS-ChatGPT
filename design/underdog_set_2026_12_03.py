"""The Underdog set for Community Chest, 2026-12-03 8:11 PM (Aria). Run once; keeps a backup and refuses to run twice.

Dad: the underdog cards are good; make a small set of 8 to 16 that give to the poor and take from the rich, each aimed at a different
aspect, most and least. Notes of his: Property Tax Assessor pays $25 PER property, not $25 in all; Tall Poppy is not feasible because
the boards have no end and nothing says who is furthest ahead, so it becomes a Public Works buff (Town Hall Grant); and he asked how
Dividend Share is settled, which was not defined; it now pays a flat $10 per share (a placeholder for Aether). Captions are Aria's
first tries. Three cards already existed (Pity Party, The Crown Is Heavy, Underdog Day) and move to Community Chest with the nine new.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_underdog_set_2026-12-03.json"
STAMP = "revised 2026-12-03"
EXISTING = ["Pity Party", "The Crown Is Heavy", "Underdog Day"]
NEW = [
    ("Soup Kitchen", "The soup is free. So, apparently, is the property next door.",
     "The player with the fewest properties takes the nearest unowned property for free.", "Ties for fewest: Aether decides."),
    ("Barn Raising", "Forty neighbors, one barn, and a great deal of pie.",
     "The player with the fewest buildings builds one house for free.", "Ties for fewest: Aether decides. A player with no property cannot build; they collect $100 instead (Aria's fallback)."),
    ("Job Fair", "The booth had a banner, a bowl of mints, and a man who said they are always hiring.",
     "The player with the fewest Employees draws one Employee card for free.", "Ties for fewest: Aether decides. If the Employee deck is empty, nothing happens (the rulebook's own rule)."),
    ("Starter Portfolio", "A shoebox of old certificates, found in a grandfather's closet.",
     "The player with the fewest shares takes one share of any company for free.", "Ties for fewest: Aether decides."),
    ("Property Tax Assessor", "He measured your hallway with a laser, said hm, and wrote something down.",
     "The player with the most properties pays $25 for each property they own to the player with the fewest.", "Dad: $25 PER property. Aether: this can be large for a big owner; cap or leave it?"),
    ("The Rich Pay for Lunch", "The check came. Everyone looked at you.",
     "The player with the most cash pays $50 to each other player.", "With five or six seats this is $200 to $250 out of one pocket; Aether balances."),
    ("Town Hall Grant", "The mayor cut the ribbon with scissors the size of a door.",
     "The player with the fewest Public Works buildings draws a Public Works card and builds it for free on a property they own.", "Replaces Tall Poppy, which could not work (the boards have no end, so nothing says who is furthest ahead). Dad: a Public Works buff instead."),
    ("Dividend Share", "The company threw a party. The biggest shareholder got the bill.",
     "The player holding the most shares pays each other player $10 for each share they own.", "Dad asked which dividend: the first version never said. This flat $10 a share is Aria's placeholder; the alternative is the current dividend of their biggest holding. Aether decides."),
    ("Raid the Pantry", "The cupboard was bare, except at the big house, where everything was labeled.",
     "The player holding the most held cards gives one of their choice to the player holding the fewest.", "Ties: Aether decides. Held cards may be hidden; the gift is the giver's choice, so nothing is revealed by it."),
]


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    by = {c["title"]: c for c in ours}
    missing = [t for t in EXISTING if t not in by]
    clash = [t for t, *_ in NEW if t in by]
    if missing or clash:
        raise SystemExit(f"cannot apply: missing {missing}, already present {clash}")
    shutil.copy(path, BACKUP)
    for t in EXISTING:
        by[t]["deck"] = "Community Chest"
        by[t]["status"] = STAMP
        by[t]["aether"] = (by[t].get("aether") or "") + " Part of the Underdog set (Dad 8:11 PM): give to the poor, take from the rich."
    for title, caption, rule, aether in NEW:
        ours.append({"title": title, "caption": caption, "rule": rule, "aether": aether, "deck": "Community Chest", "kind": "play_now",
                     "status": STAMP, "source": "Dad 2026-12-03 8:11 PM"})
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"moved {len(EXISTING)} existing and added {len(NEW)} new Underdog cards to Community Chest")


if __name__ == "__main__":
    main()
