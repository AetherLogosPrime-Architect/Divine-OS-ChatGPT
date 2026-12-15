"""The third five new place cards, 2026-12-05 (Aria). Run once; backup; refuses to run twice.

Dad, 10:27 AM: "yes lets go ahead with 5 more cards". Five of the places that still have no card (checked: the only mention in
the design folder is the list of places without one), each from a real thing that happens there, each with a different roll kind
from the toolbox. Dad's picks, 10:57 AM: Woodward A, Mulholland A, South Street with "Ummmm..." and a $15 penalty (the cost of a
cheesesteak), Wacker Drive "both are good" (the other caption is kept as alt_caption, never tossed), Temple Square caption still
open (new proposal below, status says so). All amounts are placeholders to tune against each property's rent; facts about each
real place are unchecked.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_place_cards_three_2026-12-05.json"
BUY = " If the property is unowned, you may buy it as normal."
# (title, caption, alt_caption or None, rule, roll_type, status)
CARDS = [
    ("Temple Square (Salt Lake City), The Choir Rehearsal",
     "The choir stopped to fix one note. You had not noticed anything wrong. You had been crying since the first one.",
     "It was only a rehearsal. Three hundred voices, no microphones, and you still looked around for the speaker.",
     "Advance as normal; before you pay any rent, name a number from 1 to 6, then roll a die. If you roll your number exactly, "
     "the owner is in tears, no rent is due, and every other player pays you $20 for the goosebumps. If you are off by one, no rent is due. "
     "Anything else, you cry through the whole rehearsal, lose your next turn, and pay rent as normal." + BUY,
     "named_number", "new 2026-12-05, caption open (Dad 10:57 AM: first one did not say what happened; second was good)"),
    ("South Street (Philadelphia), The Cheesesteak Line",
     "You practiced your order for forty minutes. The window asked, and you said 'Ummmm...'",
     "Everyone in line knew exactly what to say. At the window your mouth ordered something else, and you ate it.",
     "Advance as normal; before you pay any rent, choose: pay rent as normal, or join the line and roll a die. "
     "On 1-3 you freeze at the window: lose your next turn and pay rent plus $15. On 4-5 you order right and no rent is due. "
     "On a 6 you order like a local, no rent is due, the line applauds, and every other player pays you $25." + BUY,
     "choice", "new 2026-12-05, Dad 10:57 AM picked A with 'Ummmm...' and the $15 penalty"),
    ("Woodward Avenue (Detroit), The Dream Cruise",
     "Seventy-year-old cars, driven at four miles an hour, polished at every red light. Nobody honks. Everybody just wants to be seen.",
     "Every car here is older than you and better kept. The one in front is being wiped down while moving.",
     "Advance as normal; before you pay any rent, roll two dice. On doubles you win Best in Show: no rent is due and you collect $150 from the Bank. "
     "On a total of 10 or more without doubles you are waved through and no rent is due. On anything else you sit in the line of cars and pay rent as normal." + BUY,
     "doubles", "new 2026-12-05, Dad 10:57 AM picked A; dice liked"),
    ("Wacker Drive (Chicago), The Wind Off the River",
     "You walked into the wind at a 45-degree angle for six blocks. A man in a suit passed you doing the same angle, the other way.",
     "It's not a breeze. It's a decision the whole city made, between two buildings, about you.",
     "Advance as normal; before you pay any rent, roll a die. On 1-2 the wind takes something: return one item or card you hold to its pile, and pay rent as normal. "
     "On 3-4 you lean in and pay half rent. On 5-6 the wind sweeps a card out of another player's hand: take one at random from any player of your choice, and no rent is due." + BUY,
     "range", "new 2026-12-05, Dad 10:57 AM: both captions good, dice liked"),
    ("Mulholland Drive (Los Angeles), The Overlook",
     "Two hundred people took the same photo of the same view. All of them said 'it doesn't do it justice.'",
     "The lights of the whole city. Somebody down there is still on hold.",
     "Advance as normal; before you pay any rent, pick any other player and each of you rolls a die. If you roll higher you have the better spot and no rent is due; "
     "if they roll higher you pay rent as normal; on a tie you share the view and pay half rent." + BUY,
     "duel", "new 2026-12-05, Dad 10:57 AM picked A"),
]


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    by = {c["title"] for c in ours}
    clash = [c[0] for c in CARDS if c[0] in by]
    if clash:
        raise SystemExit(f"already exist {clash}")
    shutil.copy(path, BACKUP)
    for title, caption, alt, rule, kind, status in CARDS:
        ours.append({
            "title": title, "caption": caption, "alt_caption": alt, "rule": rule, "deck": "unassigned",
            "kind": "place_card", "roll_type": kind, "status": status, "source": "Dad 2026-12-05 10:27 AM",
            "aether": "Third five of the places without a card. Each carries a roll_type from the toolbox. Open: tune each roll against the property's rent; facts about each real place are unchecked.",
        })
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"added {len(CARDS)} place cards")


if __name__ == "__main__":
    main()
