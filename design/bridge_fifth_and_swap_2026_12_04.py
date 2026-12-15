"""The fifth Bridge Crossing, and The Wrong Bridge swapped for version D, 2026-12-04 (Aria). Run once; backup; refuses to run twice.

Dad, 4:30 PM: "yes i like C and you can replace the wrong bridge with D as its the better version".
C: "You crossed the famous bridge and felt very London. It was Tower Bridge. The real one is in a desert." (the fifth card)
D replaces the photo-from-the-back line on The Wrong Bridge: "You took a hundred photos of Tower Bridge. London Bridge was right behind you,
very plain, and used to it."
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_bridge_fifth_2026-12-04.json"
SWAP_TITLE = "The Wrong Bridge"
OLD = "You took a photo of the wrong bridge. It looked like the right one from the back."
NEW_D = "You took a hundred photos of Tower Bridge. London Bridge was right behind you, very plain, and used to it."
FIFTH = ("The Famous Bridge", "You crossed the famous bridge and felt very London. It was Tower Bridge. The real one is in a desert.")


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    by = {c["title"]: c for c in ours}
    if SWAP_TITLE not in by or by[SWAP_TITLE]["caption"] != OLD or FIFTH[0] in by:
        raise SystemExit("cards not in the expected state")
    shutil.copy(path, BACKUP)
    by[SWAP_TITLE]["caption"] = NEW_D
    fifth = dict(by["The Bridge Is Fine"])
    fifth["title"], fifth["caption"] = FIFTH
    fifth["source"] = "Dad 2026-12-04 4:30 PM"
    fifth["aether"] = "The fifth of five Bridge Crossings (the official count). Held. One London Bridge space per board, so crossing goes to the other board."
    ours.append(fifth)
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print("swapped The Wrong Bridge to D and added The Famous Bridge")


if __name__ == "__main__":
    main()
