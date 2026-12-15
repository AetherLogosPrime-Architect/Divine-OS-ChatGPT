"""Dad's follow-up fix, 2026-12-03 2:44 PM (Aria): The Trading Floor Tango has the same hole as Fat Finger, a player with no stock.

My first fallback (no swap, collect $50) handed out free money for a hole, which is the opposite of wonky. New fallback: if either
of you has no share, you swap token positions instead, which is wonky and matches Dad's earlier ruling that swaps trade positions.
Run once; keeps a backup and refuses to run twice.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_exchange_fixes_two_2026-12-03.json"
BASE = "Advance to the Stock Exchange; if you pass a Pay Corner, collect your income. "


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    card = next((c for c in ours if c["title"] == "The Trading Floor Tango"), None)
    if card is None:
        raise SystemExit("The Trading Floor Tango not found")
    shutil.copy(path, BACKUP)
    card["rule"] = (BASE + "Swap one share with the player on your left, each handing over one share picked blind by the other. "
                    "If either of you has no share, you swap token positions instead.")
    card["aether"] = ("Dad 2:44 PM: same no-stock hole as Fat Finger. Aria's answer: swap positions instead (wonky, and never free money). "
                      "Aether: arriving by a card counts as landing? All amounts placeholders.")
    card["status"] = "revised 2026-12-03"
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print("Trading Floor Tango fixed")


if __name__ == "__main__":
    main()
