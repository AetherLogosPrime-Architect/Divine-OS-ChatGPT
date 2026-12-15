"""The sixth Transit Token, The Crowd Took You, 2026-12-04 (Aria). Run once; backup; refuses to run twice.

Dad, 2:33 PM: "i love D i liked your first one for the concept of the crowd dragging you in so id add the first part of B so
'Four hundred people moved at once. The doors closed. You were already inside. You don't remember choosing this. Nobody ever does.'"
A forced token (three held, three forced, six in all).
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_transit_crowd_2026-12-04.json"
TITLE = "The Crowd Took You"
CAPTION = "Four hundred people moved at once. The doors closed. You were already inside. You don't remember choosing this. Nobody ever does."


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    by = {c["title"]: c for c in ours}
    if TITLE in by:
        raise SystemExit("already exists")
    if "Commitment" not in by:
        raise SystemExit("Commitment (the forced token to copy the rule from) not found")
    shutil.copy(path, BACKUP)
    ours.append({
        "title": TITLE, "caption": CAPTION, "rule": by["Commitment"]["rule"], "deck": "Travel Voucher", "kind": "travel", "copies": 1,
        "status": "new 2026-12-04", "source": "Dad 2026-12-04 2:33 PM",
        "aether": "The sixth Transit Token and the third forced one (three held, three forced). Open: how a forced token is triggered at a crossing, and what happens if you never reach one.",
    })
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print("added The Crowd Took You")


if __name__ == "__main__":
    main()
