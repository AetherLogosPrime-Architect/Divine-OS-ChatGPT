"""Dad's three fixes to the Stock Exchange cards, 2026-12-03 2:40 PM (Aria). Run once; keeps a backup and refuses to run twice.

Dad: a gift of shares is too powerful, and since some cards should be a little negative, you pick the share of your choice and the
other players split the cost; the early-bird card is a 50/50 roll, half price or double; and Fat Finger needs an answer for a
player who has no stock.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_exchange_fixes_2026-12-03.json"
BASE = "Advance to the Stock Exchange; if you pass a Pay Corner, collect your income. "

FIXES = {
    "A Gift of Shares": {
        "title": "The Whip-Round",
        "caption": "They passed the hat round for you. It was not optional. Somebody wrote your name on the hat.",
        "rule": BASE + "Choose one share of any company. Every other player splits its par price between them, evenly, and you take the share. "
                       "A player who cannot pay their part sells or mortgages to do it.",
        "aether": "Dad 2:40 PM: a gift of shares was too powerful, so it became a whip-round the other players pay for. Title is Aria's. "
                  "Aether: rounding of the split, and what happens when someone truly cannot pay.",
    },
    "The Early Bird Gets the Share": {
        "caption": "You got there at six in the morning. The only other person there was the janitor, who is also a shareholder. He set the price.",
        "rule": BASE + "Roll a die before you buy. On 1-3 you may buy one share at half its par price; on 4-6 it costs double. Buying is your choice either way.",
        "aether": "Dad 2:40 PM: a 50/50 roll between half price and double. Now a mixed card rather than a good one: Aria "
                  "re-labelled it. Chance now has one good (Opening Bell Luck), one mixed, two bad.",
    },
    "Fat Finger": {
        "rule": BASE + "Roll a die: on an odd number you must buy two shares of the same company at par; on an even number you must sell one share "
                       "to the Bank at half par. If you own no share to sell, you pay $100 to the Pool instead.",
        "aether": "Dad 2:40 PM asked what happens with no stock. Aria's answer: pay $100 to the Pool, so the roll can never do nothing.",
    },
}


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    by = {c["title"]: c for c in ours}
    missing = [t for t in FIXES if t not in by]
    if missing:
        raise SystemExit(f"cards not found: {missing}")
    shutil.copy(path, BACKUP)
    for old_title, change in FIXES.items():
        by[old_title].update(change)
        by[old_title]["status"] = "revised 2026-12-03"
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print("three Stock Exchange cards fixed")


if __name__ == "__main__":
    main()
