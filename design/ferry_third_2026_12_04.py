"""The third Ferry Ticket, 2026-12-04 (Aria). Run once; backup; refuses to run twice.

Dad, 4:40 PM: loves A (the safety demonstration) and D (the seagull sign), and asked whether ferries really have safety demonstrations. Checked:
ferries are generally required to give a pre-departure safety briefing, but usually as an announcement or a video, not a live demonstration, so
the caption says "announcement". D (the seagull sign) is parked because a seagull is already in The Fog and the Seagull.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_ferry_third_2026-12-04.json"
RULE = "Held: keep until needed (or expired); play on your turn instead of rolling: advance to any Harbor. Do not pay rent."
TITLE = "The Safety Announcement"
CAPTION = "The safety announcement lasted longer than the crossing. You listened to every word. It was the first time in your life."


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    if any(c["title"] == TITLE for c in ours):
        raise SystemExit("already exists")
    shutil.copy(path, BACKUP)
    ours.append({
        "title": TITLE, "caption": CAPTION, "rule": RULE, "deck": "Travel Voucher", "kind": "held", "copies": 1,
        "status": "new 2026-12-04", "source": "Dad 2026-12-04 4:40 PM",
        "aether": "The third of three Ferry Tickets (official count 3). Parked for a later card or a running joke: 'The sign said do not feed the seagulls. You didn't. The seagull fed itself.'",
    })
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print("added The Safety Announcement")


if __name__ == "__main__":
    main()
