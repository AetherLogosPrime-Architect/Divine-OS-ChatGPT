"""Bait and Switch as Dad described it, and captions for the first five held-and-hidden cards, 2026-12-03 8:24 PM (Aria).
Run once; keeps a backup and refuses to run twice.

Dad: you put up one of YOUR OWN properties as the bait; the switch is that the rival is FORCED to take it even if they do not want it,
and must give back properties that match its value; buildings on the properties they give go back to the Bank and the money is returned
to their owner, but the properties are traded; it can take several properties for one (even a whole cheap block) depending on the bait;
the drawer cannot ask for more than the rival possesses. The rule text is Aria's wording of that; the guard of at most three properties
is Aria's suggestion, flagged for Dad and Aether.
Captions: Poison Pen Letter (his wording), The Frame-Up (my first try), Sabotage the Hotel (my second), Termites (original, with
"turned"), Demolition Derby (original, unchanged).
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_bait_and_switch_2026-12-03.json"

BAIT_RULE = (
    "Held and hidden. Play it on your turn: put up one of your own properties as the bait and name a rival. They MUST take it, even if "
    "they do not want it. You then choose properties of theirs that add up to the bait's value (the cost of any houses or hotel counts "
    "toward a property's value) and they hand those over. Buildings on the properties they hand over go back to the Bank, and they are "
    "paid for them, but the properties change hands. You cannot ask for more than the rival owns."
)
BAIT_NOTE = (
    "Dad 8:24 PM: the drawer's own property is the bait and the rival is forced to take it; the rival's properties are taken to match its "
    "value; buildings are sold back to the Bank and their owner is paid; it may take several properties for one, even a whole cheap block; "
    "never more than the rival owns. Aria's open suggestions: count value as price plus building cost; if no exact match, the closest "
    "and the difference in cash; and a guard of at most three of the rival's properties per card so one card cannot strip a player. "
    "Aether balances."
)
CAPTIONS = {
    "Poison Pen Letter": "It reads: \"Dear friend, I hope this finds you well.\" It did not find you well.",
    "The Frame-Up": "You planted the evidence, walked back, and spent your whole next turn washing your hands.",
    "Sabotage the Hotel": "You swung at midnight. The hammer hit the right wall and, regrettably, the wrong one.",
    "Termites": "They have been at it for years. They turned out to be YOUR termites.",
}


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    by = {c["title"]: c for c in ours}
    missing = [t for t in [*CAPTIONS, "Bait and Switch"] if t not in by]
    if missing:
        raise SystemExit(f"cards not found: {missing}")
    shutil.copy(path, BACKUP)
    for title, caption in CAPTIONS.items():
        by[title]["caption"] = caption
    by["Bait and Switch"]["rule"] = BAIT_RULE
    by["Bait and Switch"]["aether"] = BAIT_NOTE
    by["Bait and Switch"]["status"] = "revised 2026-12-03"
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"rewrote Bait and Switch and {len(CAPTIONS)} captions")


if __name__ == "__main__":
    main()
