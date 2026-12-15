"""Captions after Aria's second look at flat ones, 2026-12-05. Run once; backup; refuses twice.

Dad, 12:43 PM: Costume Party A; Do-Over B; Weather Report set aside (its own rule needs work); Charity Gala keeps the proverb twist (he liked it);
Snake Eyes B with 'got its confidence back' (his words); Starter Portfolio D (the grandpa 'back in my day'), B kept as alternate; Town Hall Grant B,
C kept as alternate; Ribbon Cutting needs alternatives (shown to him, not applied). Every replaced caption is kept in other_tries, never tossed.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_caption_second_look_2026-12-05.json"
# title, new caption, alt_caption (or None), expected old caption
CHANGES = [
    ("Costume Party",
     "The invitation said 'come as anyone you like.' Everyone came as someone else. Rent is awkward.", None,
     "Everyone came as someone else. Rent is awkward."),
    ("Do-Over",
     "Pretend that did not happen. It happened. Everyone has agreed to pretend, and will bring it up at every family dinner.",
     "Pretend that did not happen. It happened. Do it again, with confidence.",
     "Pretend that did not happen. It happened. Do it again."),
    ("Charity Gala",
     "Charity begins at home. Tonight it also ended there.", None,
     "Black tie, red faces."),
    ("Snake Eyes Day",
     "Snake eyes has been the lowest roll in the game for as long as there have been dice. Today it got its confidence back.",
     "Everyone calls it the worst roll in the game. Today it's the only one that pays.",
     "Today the ones are special, and everyone else is jealous."),
    ("Starter Portfolio",
     "Grandpa left you a stock. It is the only thing he ever handed over without saying 'back in my day.'",
     "The broker saw you standing there with no shares and looked at you the way people look at a lost dog. Then he gave you one.",
     "A shoebox of old certificates, found in a grandfather's closet."),
    ("Town Hall Grant",
     "The grant paid for a building and a plaque. The plaque is the bigger of the two.",
     "The town approved the grant in a unanimous vote of three people, one of whom was asleep.",
     "The mayor cut the ribbon with scissors the size of a door."),
]


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    by = {c["title"]: c for c in ours}
    bad = [t for t, _n, _a, old in CHANGES if by[t]["caption"] != old]
    if bad:
        raise SystemExit(f"captions not as expected: {bad}; nothing changed")
    shutil.copy(path, BACKUP)
    for title, new, alt, old in CHANGES:
        card = by[title]
        card["other_tries"] = card.get("other_tries", []) + [old]
        card["caption"] = new
        if alt:
            card["alt_caption"] = alt
        card["status"] = "caption changed 2026-12-05, Dad 12:43 PM picked it; the older line is kept in other_tries"
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"changed {len(CHANGES)} captions")


if __name__ == "__main__":
    main()
