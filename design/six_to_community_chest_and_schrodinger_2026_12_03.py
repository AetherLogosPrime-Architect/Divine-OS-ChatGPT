"""Dad's rulings of 2026-12-03 3:14 PM (Aria): six more cards go from Shenanigans to Community Chest, and a new Chance card.

Dad: "yes all of these can go in community chest its perfect, also since we only have 2 cats i have an idea for a chance card
'Shrodingers Box' (with a funny story about how the cat is in superposition of good and evil lol) and you roll a dice and its 50/50
fortune or black cat spawn lol".
Four of the six are ours and move here; the other two are official cards (A Diverse Portfolio Pays Off!, Holiday Season), which
move in build_sheets.py (MOVES). Run once; keeps a backup and refuses to run twice.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_six_and_schrodinger_2026-12-03.json"
MOVES = ("Bailout Piñata", "The Merger", "The Settlement Check", "Estate Sale")
BOX = {
    "title": "Schrödinger's Box",
    "caption": "There is a cat in the box. Until somebody looks, it is both the luckiest cat in the world and the unluckiest. Somebody is about to look.",
    "rule": "Open the box where you stand and roll a die: on 1-3 the Fortune Cat appears on your square; on 4-6 the Black Cat appears on your square. Then play that cat exactly as its own card says, with you as the player who played it.",
    "aether": "Dad 3:14 PM: a Chance card, 50/50 between the two cats, so the cats have a third card. Uses the rules on The Fortune Cat and The Black Cat. Open: if a cat is already wandering, does a second one join?",
    "deck": "Chance", "kind": "play_now", "status": "revised 2026-12-03", "source": "Dad 2026-12-03 3:14 PM",
}


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    by = {c["title"]: c for c in ours}
    missing = [t for t in MOVES if t not in by]
    if missing or BOX["title"] in by:
        raise SystemExit(f"cannot apply: missing {missing}, or the box already exists")
    shutil.copy(path, BACKUP)
    for title in MOVES:
        by[title]["deck"] = "Community Chest"
        by[title]["status"] = "revised 2026-12-03"
        by[title]["aether"] = (by[title].get("aether") or "") + " Moved from Shenanigans to Community Chest (Dad 3:14 PM)."
    ours.append(BOX)
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print("moved four of ours to Community Chest; added Schrödinger's Box to Chance")


if __name__ == "__main__":
    main()
