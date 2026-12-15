"""Mark the Stock Exchange advance cards as travel too, 2026-12-04 (Aria). Run once; backup; refuses to run twice.

Dad, 12:11 PM: "we dont want to leave anything stock, we can keep the stock exchange advance cards but they should all get
funny captions and could do other things as well". So every card whose rule is an advance to the Stock Exchange gets kind
"travel" (all 21 were "play_now": the five Stock Tip cards and the sixteen themed ones). Decks do not change.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_stock_exchange_travel_2026-12-04.json"


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    hits = [c for c in ours if "Advance to the Stock Exchange" in (c.get("rule") or "")[:60] and c.get("kind") == "play_now"]
    if len(hits) != 21:
        raise SystemExit(f"expected 21 Stock Exchange advance cards, found {len(hits)}")
    shutil.copy(path, BACKUP)
    for c in hits:
        c["kind"] = "travel"
        c["status"] = "marked travel 2026-12-04"
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"marked {len(hits)} Stock Exchange advance cards as travel")


if __name__ == "__main__":
    main()
