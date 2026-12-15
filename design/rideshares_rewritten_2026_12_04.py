"""All six Rideshares rewritten for the shared ride, 2026-12-04 (Aria). Run once; backup; refuses to run twice.

Dad's picks across 4:53 PM, 5:05 PM and 5:28 PM, from the shared-ride bank:
 forced back: the missed exit with strangers saying it is fine (It's Fine), and the wrong passenger dropped off twice (The Same Mistake Twice);
 forced ahead: the strangers on one handle (The Same Handle) and the Kevin one;
 held ahead: the a-few-extra-minutes line, ending on from when (From When);
 held back: his two picks joined, with the broken middle one dropped (Turn Around).
Parked, no slot: Aria's line about being evenly inconvenienced, and her line about the app saying the destination was passed, now to three people at
once (three, because the driver is one of the four).
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_rideshares_rewritten_second_try_2026-12-04.json"  # the first try failed before writing (a lookup by the old title); its copy in data/ is identical to ours.json and kept
CHANGES = [
    ("The Meter Did Not Care", "It's Fine", "The driver missed the exit. Three strangers said 'it's fine' in the voice that means it is not."),
    ("The Route the App Did Not Recommend", "The Same Handle", "The driver took a route the app did not recommend. Three strangers held on to the same handle."),
    ("Are You Kevin?", "Are You Kevin?", "The driver asked, 'Are you Kevin?' Three people said 'sure.' You are all Kevin now. Kevin is ahead."),
    ("The Better Offer", "The Same Mistake Twice", "The driver dropped the wrong passenger off, drove back to fix it, and dropped the wrong passenger off again."),
    ("The Held Rideshare, Ahead", "From When", "The app said 'a few extra minutes.' It did not say from when."),
    ("Turn Around", "Turn Around", "You asked to turn around. The two strangers in the back came with you, out of solidarity. None of them asked why. All of them have a theory."),
]
PARKED = (" PARKED lines Dad liked that have no slot: You paid to ride with strangers, so did they, and nobody has ever been more evenly inconvenienced; "
          "and the app calmly telling three people at once that they have passed their destination.")


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    by = {c["title"]: c for c in ours}
    missing = [old for old, _n, _c in CHANGES if old not in by]
    clash = [new for old, new, _c in CHANGES if new != old and new in by]
    if missing or clash:
        raise SystemExit(f"missing {missing}; clash {clash}")
    shutil.copy(path, BACKUP)
    for old, new, caption in CHANGES:
        by[old]["title"] = new
        by[old]["caption"] = caption
        by[old]["status"] = "rewritten for the shared ride 2026-12-04"
    from_when = next(c for c in ours if c["title"] == "From When")
    from_when["aether"] = from_when.get("aether", "") + PARKED
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"rewrote {len(CHANGES)} Rideshares")


if __name__ == "__main__":
    main()
