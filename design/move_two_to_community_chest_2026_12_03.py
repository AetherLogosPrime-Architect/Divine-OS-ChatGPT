"""Moves two Shenanigans cards to Community Chest, 2026-12-03 3:00 PM (Aria). Run once; keeps a backup and refuses to run twice.

Dad: Shenanigans is two over its 100; the pug mayor (Election Day) is Community Chest shaped, and so is Block Party; Costume Party
stays in Shenanigans. Block Party's host does not draw: every OTHER player goes to the nearest Community Chest and draws, and the
host cleans up the mess (Dad's words: "you just get to clean up the mess").
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_move_to_community_chest_2026-12-03.json"
MOVES = ("Election Day", "Block Party")
BLOCK_PARTY_RULE = ("Every other player advances to the nearest Community Chest square and draws a card. "
                    "You, the host, stay where you are and draw nothing; you just clean up.")


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    by = {c["title"]: c for c in ours}
    missing = [t for t in MOVES if t not in by]
    if missing:
        raise SystemExit(f"cards not found: {missing}")
    shutil.copy(path, BACKUP)
    for title in MOVES:
        by[title]["deck"] = "Community Chest"
        by[title]["status"] = "revised 2026-12-03"
        by[title]["aether"] = "Moved from Shenanigans to Community Chest (Dad 3:00 PM; Shenanigans was 2 over)."
    by["Block Party"]["rule"] = BLOCK_PARTY_RULE
    by["Block Party"]["aether"] += " The host does not draw: a small, funny cost for whoever draws it."
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print("moved:", ", ".join(MOVES))


if __name__ == "__main__":
    main()
