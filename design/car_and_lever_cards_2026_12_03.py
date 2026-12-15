"""Three cards from Dad's 3:57 PM ideas, 2026-12-03 (Aria): a free car on Chance, and the track-switching pair (a held use card and
an Employee who does the same thing permanently for a high salary).

Dad: a Chance card that just says YOU WON A NEW CAR with a funny game-show caption, so a car can also be had free; and a use card
and an Employee that let you choose the lane at a Transit Station (straight on, inner or outer); the Employee is permanent and
costs a high salary because it is powerful. Titles, captions and wording are Aria's proposals. The rulebooks never mention a car:
it is our own item, and where you buy one and for how much is not decided. Run once; keeps a backup and refuses to run twice.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_car_and_lever_2026-12-03.json"
CARDS = [
    {"title": "You Won a New Car!!", "deck": "Chance", "kind": "play_now",
     "caption": "A man with very white teeth pointed at you. There was a curtain. Behind the curtain was a car, and behind the car was a contract nobody read.",
     "rule": "Take a Car for free. (A Car is an extra die on every roll of yours; the Car rules are not final.)",
     "aether": "Dad 3:57 PM: a free-car chance next to the expensive way to buy one. The rulebooks never mention cars, so a Car is our own item: where it is bought and for how much is undecided, and its odds are in the draft (third die: doubles 44% of rolls, three doubles in a row 8.8% of turns, triples 2.8%)."},
    {"title": "Pull the Lever", "deck": "Shenanigans", "kind": "held",
     "caption": "Somebody left the track switch unguarded. Somebody is you.",
     "rule": "Held, one use. When you would pass a Transit Station, you choose your track instead of the usual even-or-odd rule: stay straight on, go to the inner track, or go to the outer track. Then the lever is spent.",
     "aether": "Dad 3:57 PM. The usual rule (rulebook_main.txt, Railroads/Transit Stations): an even roll rides the Transit Station to the other track, an odd roll stays. Open: how 'inner' and 'outer' read on the boards with four rings."},
    {"title": "The Signalman", "deck": "Employee", "kind": "employee",
     "caption": "He has strong opinions about trains. Everyone else has strong opinions about his salary.",
     "rule": "Employee card. As long as you hold him, every time you would pass a Transit Station you choose your track: straight on, inner or outer. He draws a high salary.",
     "aether": "Dad 3:57 PM: the permanent twin of Pull the Lever, with a high salary because it is powerful. Salary amount for Aether: higher than the other Employees."},
]


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    titles = {c["title"] for c in ours}
    clash = [c["title"] for c in CARDS if c["title"] in titles]
    if clash:
        raise SystemExit(f"already exist: {clash}")
    shutil.copy(path, BACKUP)
    for c in CARDS:
        ours.append({**c, "status": "revised 2026-12-03", "source": "Dad 2026-12-03 3:57 PM"})
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"added {len(CARDS)} cards")


if __name__ == "__main__":
    main()
