"""Caption batch four, numbers 14 and 16 to 20 of the 26 Nobody captions, 2026-12-03 5:23 PM (Aria). Dad's picks and his additions.
Run once; keeps a backup and refuses to run twice.

The Understudy: my second new try (the union). Smear Campaign: the concerned-citizen line, and the effect now lasts three turns
because it is a campaign (his ruling). Wrecking Ball: NOT changed, he likes the original. Trading Spaces: my second try plus his line
about the pool and the kitchen. Leap Day: my first try plus his line, you are not special. The Intern: my first try.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_captions_batch_four_2026-12-03.json"
NEW = {
    "The Understudy": "The star has food poisoning. You have the lead, and the union has rules about who gets paid.",
    "Smear Campaign": "Paid for by Concerned Citizens. There is one concerned citizen, and he has a printer.",
    "Trading Spaces": "You redecorated theirs. They redecorated yours. Your couch is in their pool. Their pool is your kitchen.",
    "Leap Day": "An extra day, once every four years. You will spend it exactly like the others. You are not special.",
    "The Intern": "His title is Associate. His salary is exposure. He is extremely enthusiastic.",
}
SMEAR_RULE = ("A rival cannot collect rent on one property of your choice for three of your own turns; you pay $100 to the Pool for the printing.")


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    by = {c["title"]: c for c in ours}
    missing = [t for t in NEW if t not in by]
    if missing:
        raise SystemExit(f"cards not found: {missing}")
    shutil.copy(path, BACKUP)
    for title, caption in NEW.items():
        by[title]["caption"] = caption
    by["Smear Campaign"]["rule"] = SMEAR_RULE
    by["Smear Campaign"]["aether"] = "Dad 5:23 PM: lasts three turns because it is a campaign. Counted in the drawer's own turns (Aria's reading); Aether confirms how a turn is counted with five or six players."
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    left = sum(1 for c in ours if "nobody" in (c.get("caption") or "").lower())
    print(f"rewrote {len(NEW)} captions and the Smear Campaign rule; captions still using Nobody: {left}")


if __name__ == "__main__":
    main()
