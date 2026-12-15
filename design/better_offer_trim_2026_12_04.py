"""Trim The Better Offer, 2026-12-04 (Aria). Run once; backup; refuses to run twice.

Dad, 3:31 PM: "the driver forgot you were in the cab is a bit fat it may need trimmed to punch better". The card already says move back, so the
closing "You are now moving backward." only explains the rule; the joke is the forgetting and the turning back.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_better_offer_trim_2026-12-04.json"
TITLE = "The Better Offer"
CAPTION = "The driver got another ride offer and forgot you were in the cab. He turned back for the other passenger."


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    by = {c["title"]: c for c in ours}
    if TITLE not in by:
        raise SystemExit("card not found")
    shutil.copy(path, BACKUP)
    by[TITLE]["caption"] = CAPTION
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print("trimmed The Better Offer")


if __name__ == "__main__":
    main()
