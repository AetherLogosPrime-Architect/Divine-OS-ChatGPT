"""Last Call steals the auction, 2026-12-03 10:01 PM (Aria). Run once; keeps a backup and refuses to run twice.

Dad: Last Call should steal the auction from the highest bidder, and you pay their full price plus $10 so it is clear. (It was: after
the last bid, raise once more by $10.)
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_last_call_2026-12-03.json"


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    card = next((c for c in ours if c["title"] == "Last Call"), None)
    if card is None:
        raise SystemExit("Last Call not found")
    shutil.copy(path, BACKUP)
    card["rule"] = "Held. After the last bid in an auction, play it to steal the auction from the highest bidder: you win it, and you pay their full price plus $10."
    card["aether"] = ((card.get("aether") or "") + " Dad 10:01 PM: it now steals the auction from the highest bidder; you pay their full bid plus $10 so it is clear. "
                      "Open: if you cannot afford it, the steal fizzles and the high bidder keeps it.").strip()
    card["status"] = "revised 2026-12-03"
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print("Last Call now steals the auction; caption:", card.get("caption"))


if __name__ == "__main__":
    main()
