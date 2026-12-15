"""The Cell Phone item, 2026-12-04 (Aria). Run once; backup; refuses to run twice.

Dad, 12:11 PM: "we could also add another item, a cell phone ... the cell phone would allow you to use the stock exchange when
drawing the card without traveling there". 12:22 PM: "for the cellphone i love A as it also explains what it does and the
flashlight joke is good". The price is a placeholder (the Taxi is $100); Aether balances it.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_cell_phone_2026-12-04.json"
CARD = {
    "title": "Cell Phone",
    "caption": "It's a phone, a broker and a flashlight. You mostly use it as the flashlight.",
    "rule": "Item, $200 (placeholder; Aether balances it): when you draw a Stock Exchange card you may do its Exchange part from where you stand. You do not travel, and you collect no pay corners, because you did not pass them.",
    "deck": "unassigned",
    "kind": "other",
    "status": "new 2026-12-04",
    "source": "Dad 2026-12-04 12:11 PM",
    "aether": "Dad's item idea. Open: the price, whether it is one use or kept, and where it is sold (the Car Lot like the Taxi, or a shop). Also open: a stock broker Employee that does the same once per use (none exists today).",
}


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    if any(c["title"] == CARD["title"] for c in ours):
        raise SystemExit("Cell Phone already exists")
    shutil.copy(path, BACKUP)
    ours.append(CARD)
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print("added the Cell Phone item")


if __name__ == "__main__":
    main()
