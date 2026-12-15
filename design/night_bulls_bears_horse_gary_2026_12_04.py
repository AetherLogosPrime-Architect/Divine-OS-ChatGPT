"""Dad's picks, 2026-12-04 just after midnight (Aria). Run once; keeps a backup; refuses to run twice.

The three captions themselves live in apply_spice_2026_12_03.py (SPICE) and were edited there: Bulls A (china shop),
Bears B (pie on the windowsill), the horse in Dad's own words. This script does the two other things:
 1. adds the third NO card, "Nice Try, Gary" (the official Just Say NO has two copies, so this is a new card),
 2. brings data/shenanigans_touched.json's notes in line with the new captions.
Dad also ruled: market cards may pass the investment cap, and total investment needs a ceiling of about $10,000-$25,000
(Aria suggested $15,000 to test first; Aether balances it). That is recorded in the draft, not coded here.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_night_gary_2026-12-04.json"

GARY = {
    "title": "Nice Try, Gary",
    "caption": "Gary has tried this before. He will try this again.",
    "rule": "Held. Same effect as every Just Say NO: ignore a card you drew, a card played (not drawn) by another player targeting only you, or cancel a Just Say NO used against a card you played. Keep until needed; play at any time; may be traded or sold.",
    "deck": "Shenanigans",
    "kind": "held",
    "status": "new 2026-12-04",
    "source": "Aria proposal, Dad approved the name and the line 2026-12-04 midnight",
    "aether": "Dad asked for a few more NO cards to balance the deck; this is the third (the official card has two copies). Open: how many NO cards in total, and who gets the last word when two NOs meet (Aria suggested: the player the card was aimed at).",
}

NOTE_SWAPS = [
    ("Everything is up and nobody knows why. Do not ask.", "The bulls had a quad shot and ran straight through the china shop. Your investments are up 50%. The china is a learning experience."),
    ("A bear sat on the ticker. It was not a small bear.", "Someone left a pie on the windowsill. The bears have been in. Your investments are now half a pie, and the bear is asleep on the other half."),
    ("You put it all on a horse named Probably. Probably won.", "You put it all on a horse named \"And you\". And you won."),
]


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    if any(c["title"] == GARY["title"] for c in ours):
        raise SystemExit("Nice Try, Gary already exists")
    shutil.copy(path, BACKUP)
    ours.append(GARY)
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")

    tpath = DATA / "shenanigans_touched.json"
    text = tpath.read_text(encoding="utf-8")
    swapped = 0
    for old, new in NOTE_SWAPS:
        if old in text:
            text = text.replace(old, new.replace('"', '\\"'))
            swapped += 1
    tpath.write_text(text, encoding="utf-8")
    print(f"added Nice Try, Gary; swapped {swapped} of {len(NOTE_SWAPS)} notes in shenanigans_touched.json")


if __name__ == "__main__":
    main()
