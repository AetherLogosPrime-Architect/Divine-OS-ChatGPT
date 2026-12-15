"""The Cell Phone becomes a $1000 permanent item; the Pickpocket can take an item, 2026-12-04 (Aria). Run once; backup; refuses to run twice.

Dad, 12:31 PM: "the cellphone can be a permanent item like the car so you get a choice to travel or not, and it would be $1000
like a real smart phone and we would need to add cards to steal.. actually we can add this to pickpocket take 20% of cash or an
item from a player, also we could have cards that make you lose an item or multiple items as well as finding them".
The new lose-an-item and find-an-item cards are owed, not built here.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_phone_pickpocket_2026-12-04.json"
PHONE_RULE = (
    "Permanent item, $1000 (like the Car): you keep it. Whenever you draw a Stock Exchange card you choose: travel there as the card says, "
    "or use the phone and do its Exchange part from where you stand. If you use the phone you do not travel and you collect no pay corners, "
    "because you did not pass them."
)
PICKPOCKET_RULE = "One-use item: steal 20% of the cash of a player in your lane, OR one of their items (your choice)."


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    by = {c["title"]: c for c in ours}
    for t in ("Cell Phone", "Pickpocket"):
        if t not in by:
            raise SystemExit(f"card not found: {t}")
    shutil.copy(path, BACKUP)
    by["Cell Phone"]["rule"] = PHONE_RULE
    by["Cell Phone"]["status"] = "revised 2026-12-04"
    by["Cell Phone"]["aether"] = (
        "Dad 12:31 PM: a permanent item like the Car, $1000 ('like a real smart phone'), so you choose to travel or not. Open: where it is sold "
        "(Car Lot or a shop), and a stock broker Employee that does the same once per use (none exists today). Theft: the Pickpocket now takes an item, "
        "so the phone can be stolen; Dad also wants cards that make you lose an item or several, and cards that let you find them (owed, not built)."
    )
    by["Pickpocket"]["rule"] = PICKPOCKET_RULE
    by["Pickpocket"]["status"] = "revised 2026-12-04"
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print("Cell Phone is permanent at $1000; Pickpocket takes cash or an item")


if __name__ == "__main__":
    main()
