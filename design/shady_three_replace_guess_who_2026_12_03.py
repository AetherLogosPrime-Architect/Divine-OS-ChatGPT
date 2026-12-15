"""Replaces Guess Who in Shady Business with Dad's three cards, 2026-12-03 6:35 PM (Aria). Run once; keeps a backup and refuses to run twice.

Dad: Guess Who cannot work (no list of card kinds, and he can see most of his opponents' held cards). Replaced by The Lineup (the same
card record, rewritten), plus two new cards: The Shakedown (revised so it is not lopsided, with a risk on the user) and Bad Reference
(with a balancing curse on the user). All three are Shady Business. The caption ideas are Aria's, the rulings are Dad's.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_shady_three_2026-12-03.json"
STAMP = "revised 2026-12-03"

LINEUP = {
    "title": "The Lineup",
    "caption": "Five people stand in a row under bright lights. One of them is you. Everyone has already decided.",
    "rule": "Every player secretly points at one other player. The player pointed at by the most players goes to Jail. A tie sends no one, and everyone pays $50 to the Pool.",
    "aether": "Dad 6:35 PM: replaces Guess Who. Reuses the secret-pick input (The Rumour Mill, Election Day and You Called It already need it), now for Jail. Open: a pick that must be 'one other player', and how a tie is read at five or six seats.",
}
NEW = [
    {"title": "The Shakedown",
     "caption": "A man in a nice suit looked at your property and said it would be a shame if something happened to it. It was a shame.",
     "rule": "Choose a player who owns buildings. Add up the house cost of each of their buildings. They either pay you that total, or they take that much damage: buildings of their own choice drop levels, each worth the house cost of its property, until the total is reached. But the shakedown is risky: first you roll a die, and on 1-2 you are caught, go to Jail, pay court costs, and collect no rent while you are there.",
     "aether": "Dad 6:35 PM: the old $50 per building was lopsided (a building hit costs far less than the payment). Powerful, so it carries a risk on the user. Placeholders for Aether: the 1-2 chance of being caught, and the exact court costs.",
     "deck": "Shady Business", "kind": "play_now", "status": STAMP, "source": "Dad 2026-12-03 6:35 PM"},
    {"title": "Bad Reference",
     "caption": "Your last landlord described you as colorful. The bank understood.",
     "rule": "Choose a rival. The next property they buy costs double. If you ever land on that property, you owe double its rent.",
     "aether": "Dad 6:35 PM: the curse on the rival is balanced by a curse on the user. Open: does the double rent last for the whole game, and what if the rival buys nothing.",
     "deck": "Shady Business", "kind": "play_now", "status": STAMP, "source": "Dad 2026-12-03 6:35 PM"},
]


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    by = {c["title"]: c for c in ours}
    if "Guess Who" not in by or any(c["title"] in by for c in NEW) or "The Lineup" in by:
        raise SystemExit("unexpected card state; not applying")
    shutil.copy(path, BACKUP)
    by["Guess Who"].update(LINEUP)
    by["Guess Who"]["status"] = STAMP
    ours.extend(NEW)
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print("Guess Who is now The Lineup; added The Shakedown and Bad Reference")


if __name__ == "__main__":
    main()
