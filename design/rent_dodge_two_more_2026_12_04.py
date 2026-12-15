"""Two more Rent Dodge cards, 2026-12-04 (Aria). Run once; keeps a backup; refuses to run twice.

Dad, 11:09 AM: "for rent dodge we should probably do all 3 as different cards all of these are good captions and a rent dodge
shouldnt be that rare ... Also to solve this make them held cards". The official RENT DODGE! (one copy) became
"Sorry, I'm Between Checks" in apply_spice_2026_12_03.py; these are the other two of the three captions.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_rent_dodge_two_2026-12-04.json"
RULE = "Held. Play this card to avoid paying rent on another player's property. Keep until needed; play at any time; may be traded or sold."
NEW = [
    {
        "title": "The Dog Ate My Rent",
        "caption": "The dog ate the rent. The dog does not have a bank account. The dog is not taking questions.",
    },
    {
        "title": "I Was Just Passing Through",
        "caption": "You said you were just passing through, in a hat and a different voice, to a landlord who didn't look up.",
    },
]


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    have = {c["title"] for c in ours}
    clash = [n["title"] for n in NEW if n["title"] in have]
    if clash:
        raise SystemExit(f"already exist: {clash}")
    shutil.copy(path, BACKUP)
    for n in NEW:
        ours.append({
            **n,
            "rule": RULE,
            "deck": "Shenanigans",
            "kind": "held",
            "status": "new 2026-12-04",
            "source": "Aria's captions, Dad 2026-12-04 11:09 AM: do all three as different cards, held",
            "aether": "Dad: a Rent Dodge should not be that rare, so there are now three (the official card plus these two). Open: whether three is the right number against the number of rent hits in the deck.",
        })
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"added {len(NEW)} Rent Dodge cards")


if __name__ == "__main__":
    main()
