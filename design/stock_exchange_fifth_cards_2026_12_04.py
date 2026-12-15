"""Dad 2026-12-04, 7:33 PM: a fifth Stock Exchange card in each deck (20 in all), picked from his options.

Shenanigans: C (The Mascot Got Out). Shady Business: A, with his line "your ordering fee has an ordering fee" (The Ordering Fee).
Community Chest: all three kept for now (The Group Chat, The Staff Party, The Photo at the Bell). Chance: B (The Quiet Floor).
Run once; it refuses if its backup already exists. Dollar amounts are first tries for Aether to balance.
"""

import copy
import json
from pathlib import Path

DATA = Path(__file__).parent / "data" / "ours.json"
BACKUP = DATA.with_name("ours.before_fifth_stock_exchange_2026-12-04.json")
OPEN = "Advance to the Stock Exchange; if you pass a Pay Corner, collect your income. "

NEW = [
    # (template card in the same deck, new title, caption, rest of the rule)
    ("The Landing Party", "The Mascot Got Out",
     "The Exchange mascot got out. It was a bull. It was also a man in a bull suit. Both of them ran.",
     "Roll a die to pick a company from the share list. Every shareholder in it moves ahead 1 space, and you may buy one share."),
    ("Compliance Hold", "The Ordering Fee",
     "Your order is being processed. Your ordering fee has an ordering fee.",
     "Pay $100 to the Pool, then you may buy one share."),
    ("Dividend Day Picnic", "The Group Chat",
     "Somebody made a group chat. Everyone bought in. Nobody knows who made it.",
     "A die picks a company from the share list. Every player, you included, may buy one share of it at half par."),
    ("Dividend Day Picnic", "The Staff Party",
     "The Exchange threw a party. Every share came with a hat.",
     "Every player, you included, collects $100 from the Bank, and you may also buy one share."),
    ("Dividend Day Picnic", "The Photo at the Bell",
     "Everybody crowded in for the photo. Somebody's thumb is in every one.",
     "Choose another player. You both collect $200 from the Bank, and each of you may buy one share."),
    ("Opening Bell Luck", "The Quiet Floor",
     "For once nobody was yelling. You bought a share in peace.",
     "You may buy one share at half par, and you collect $100 from the Bank. (Good.)"),
]


def main():
    if BACKUP.exists():
        raise SystemExit("already run: backup exists")
    text = DATA.read_text(encoding="utf-8")
    ours = json.loads(text)
    by = {c["title"]: c for c in ours}
    for tpl, title, _cap, _rule in NEW:
        assert title not in by, f"title already used: {title}"
        assert tpl in by, f"template missing: {tpl}"
    BACKUP.write_text(text, encoding="utf-8")
    for tpl, title, cap, rule in NEW:
        card = copy.deepcopy(by[tpl])
        card["title"], card["caption"], card["rule"] = title, cap, OPEN + rule
        card["copies"] = 1
        card["status"] = "new 2026-12-04"
        card["source"] = "Dad 2026-12-04 7:33 PM"
        ours.append(card)
    DATA.write_text(json.dumps(ours, ensure_ascii=False, indent=2), encoding="utf-8")
    print("saved", len(NEW), "new Stock Exchange cards")


if __name__ == "__main__":
    main()
