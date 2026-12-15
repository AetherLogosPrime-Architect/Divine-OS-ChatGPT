"""Captions for the second five held-and-hidden cards, plus a fix, 2026-12-03 8:39 PM (Aria). Dad's picks and wording.
Run once; keeps a backup and refuses to run twice.

Sabotage the Hotel: he meant the lobby line (the second try), which I had got wrong. Eviction Notice: the two tries combined. Rug Pull:
his combined line. Tipped Off the Cops: his line (nobody uses payphones). Joyride: five minutes, not rounds, in the caption.
Margin Call is NOT changed: he does not know what a margin call is, so card and caption need rethinking (options in the conversation).
Also removes my suggested cap of three properties from the Bait and Switch note: he pointed out a victim still gains a property.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_captions_batch_nine_2026-12-03.json"
NEW = {
    "Sabotage the Hotel": "You loosened one bolt at midnight. By morning it was a lobby.",
    "Eviction Notice": "It was taped to the door in a very unprofessional font. It said \"You have three days.\" It did not say three days from when.",
    "Rug Pull": "The website now says 404 Error. The founder moved to an island with no extradition treaty, on a yacht called \"Liquidity\".",
    "Tipped Off the Cops": "The tip was anonymous. Your smartphone's location was not.",
    "Joyride": "You only borrowed it. For five minutes. Aggressively.",
}
OLD_GUARD = " and a guard of at most three of the rival's properties per card so one card cannot strip a player"
NEW_GUARD_NOTE = (" Dad 8:39 PM: no cap is needed, because the rival still gains a property in the trade. Open: how buildings work for "
                  "the value count (rulebook: you build up to hotels with a majority of a color group and skyscrapers with a monopoly, "
                  "and must build evenly; I found no per-turn build limit in the text); Dad: we can come back to that later.")


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    by = {c["title"]: c for c in ours}
    missing = [t for t in [*NEW, "Bait and Switch"] if t not in by]
    if missing:
        raise SystemExit(f"cards not found: {missing}")
    shutil.copy(path, BACKUP)
    for title, caption in NEW.items():
        by[title]["caption"] = caption
    note = by["Bait and Switch"]["aether"].replace(OLD_GUARD, "")
    by["Bait and Switch"]["aether"] = note + NEW_GUARD_NOTE
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"rewrote {len(NEW)} captions and the Bait and Switch note")


if __name__ == "__main__":
    main()
