"""Madrid's caption becomes the 'starving' one, 2026-12-05 (Aria). Run once; backup; refuses twice.

Dad, 12:14 PM: all three were funny and "much better"; he likes B ("it says you are starving, and explains the custom"). Aria's own favorite is A
(the connector is 'line'), but B goes on the card because it also tells the reader the custom; A and C are kept as alternates.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_madrid_starving_2026-12-05.json"
TITLE = "Calle de Alcalá (Madrid), The Late Dinner"
OLD = "You asked for dinner at seven. The waiter said the kitchen opens at ten and asked if you were feeling alright."
CAPTION = "At seven you were starving. In Madrid, that word isn't used before a quarter to ten."
ALT = "At seven, you were first in line for dinner. You were also the line."
OTHERS = ["In Madrid, seven isn't early for dinner. It's late for lunch."]


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    card = next(c for c in ours if c["title"] == TITLE)
    if card["caption"] != OLD:
        raise SystemExit("Madrid caption not as expected; nothing changed")
    shutil.copy(path, BACKUP)
    older = card.get("other_tries", [])
    card["other_tries"] = OTHERS + older + [OLD]
    card["caption"] = CAPTION
    card["alt_caption"] = ALT
    card["status"] = "new 2026-12-05, Dad 12:14 PM liked all three, leaned B; the waiter version kept in other_tries"
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print("Madrid caption set")


if __name__ == "__main__":
    main()
