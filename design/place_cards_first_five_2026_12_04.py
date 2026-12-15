"""The first five new place cards, 2026-12-04 (Aria). Run once; backup; refuses to run twice.

Dad, 12:50 PM: Central Park (original caption, doubles), Beacon Street (caption B, you and the owner roll), Jackson Square
(original, name a number), Downing Street (original, dice weights reversed: here read as saved on 3-6, rent on 1-2), the
Embarcadero (original, with "the market was on the ferry"; the choose-to-board roll). Each is a normal advance with a roll
before rent and a story about the place. Whether any of this is wrong about the real place is unchecked.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_place_cards_one_2026-12-04.json"
BUY = " If the property is unowned, you may buy it as normal."
CARDS = [
    ("Central Park (New York), The Carriage Ride",
     "You took a horse-drawn carriage. The horse took the scenic route, and so did the bill.",
     "Advance as normal; before you pay any rent, roll your two regular dice: on doubles the horse bolts and carries you to the exit, and nobody gets a bill, rent included; on anything else you pay the rent as normal plus a $20 tip." + BUY),
    ("Beacon Street (Boston), The Rotary",
     "Your GPS said 'continue straight.' There is no straight. There are only rotaries.",
     "Advance as normal; before you pay any rent, you and the owner each roll a die. If you roll at least 2 higher than the owner, they are still going around the rotary and no rent is due. Otherwise you pay rent as normal." + BUY),
    ("Jackson Square (New Orleans), The Fortune Teller",
     "A woman with a deck of cards looked at your hand and said 'oh no.' Then she asked for $20.",
     "Advance as normal; before you roll, name a number from 1 to 6, then roll a die. If it matches, the fortune comes true, the owner is not home, and no rent is due. Otherwise you pay rent as normal plus $20 for the reading." + BUY),
    ("Downing Street (London), The Cat on the Step",
     "The famous black door was shut. The cat sitting on the step was not going to move for anyone.",
     "Advance as normal; before you pay any rent, roll a die: on 1-2 you pay rent as normal; on 3-6 the cat is on the doorstep, nobody gets in, and no rent is due." + BUY),
    ("The Embarcadero (San Francisco), The Ferry Building",
     "You went for the farmers market. The market was on the ferry. You were still charged for the ferry ride.",
     "Advance as normal; before you pay any rent, choose: stay on the dock and pay rent as normal, or board the ferry and roll a die. On 1-3 the ferry carries you out to the market: you pay the $14 fare, no rent is due, and you skip your next move. On 4-6 the ferry leaves without you and you pay the rent as normal." + BUY),
]


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    have = {c["title"] for c in ours}
    clash = [t for t, _c, _r in CARDS if t in have]
    if clash:
        raise SystemExit(f"already exist: {clash}")
    shutil.copy(path, BACKUP)
    for title, caption, rule in CARDS:
        ours.append({
            "title": title, "caption": caption, "rule": rule, "deck": "unassigned", "kind": "place_card",
            "status": "new 2026-12-04", "source": "Dad 2026-12-04 12:50 PM",
            "aether": "First five of the 168 places without a card. Dad: dice weights are tuned per property (the dearest places are saved least often); every place tells a story about its roll. Open: tune each roll against the property's rent; the facts about each real place are unchecked.",
        })
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"added {len(CARDS)} place cards")


if __name__ == "__main__":
    main()
