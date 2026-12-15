"""Four of the five Bridge Crossings, 2026-12-04 (Aria). Run once; backup; refuses to run twice.

Dad, 4:28 PM: "i do like 3,4,5 and 7": the falling-down line, the old guide, the wrong-bridge photo, the narrow road. There is ONE London Bridge
(one space on each board, so you cross to the other board). The Arizona line needs reframing (Tower Bridge mistaken for London Bridge); that
fifth card waits. Held, original rule: advance to London Bridge and cross to the other board on your next turn, regardless of your roll.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_bridge_crossings_2026-12-04.json"
RULE = ("Held: keep until needed (or expired); play on your turn instead of rolling: advance to London Bridge, and cross to the other board "
        "on your next turn, regardless of your roll.")
CARDS = [
    ("The Bridge Is Fine", "London Bridge is falling down. It has been falling down in a song for four hundred years. The bridge is fine."),
    ("The Guide Is Older", "The bridge is old. The guide is older. Neither of them remembers where you were going."),
    ("The Wrong Bridge", "You took a photo of the wrong bridge. It looked like the right one from the back."),
    ("The Narrow Road", "You came to London Bridge for a view. You got a shop, a house and a very narrow road."),
]


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    have = {c["title"] for c in ours}
    clash = [t for t, _c in CARDS if t in have]
    if clash:
        raise SystemExit(f"already exist: {clash}")
    shutil.copy(path, BACKUP)
    for title, caption in CARDS:
        ours.append({
            "title": title, "caption": caption, "rule": RULE, "deck": "Travel Voucher", "kind": "held", "copies": 1,
            "status": "new 2026-12-04", "source": "Dad 2026-12-04 4:28 PM",
            "aether": "One of five Bridge Crossings (the official count is 5; the fifth waits on a reframed caption). One London Bridge space per board, so crossing goes to the other board. Facts behind the captions: History.com, London Museum, Londonist.",
        })
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"added {len(CARDS)} Bridge Crossings")


if __name__ == "__main__":
    main()
