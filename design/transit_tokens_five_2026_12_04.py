"""Five of the six Transit Tokens, 2026-12-04 (Aria). Run once; backup; refuses to run twice.

Dad, 2:28 PM: swap "Commitment" and "The Early Train" (Commitment sounds like a forced gamble, so it becomes forced; the Early Train
becomes held), fix "three turns" to "three weeks" on the pocket token, add "Or was he?" to the Wrong Conductor, and wants alternatives
for "The Crowd Took You" (not saved yet). Three held, three forced (the sixth, the Crowd, waits on a new caption).
Forced reading, to confirm with Dad: it cannot be used when you want; it goes off the next time you reach a track crossing, where you
still choose which way to go or to go straight.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_transit_tokens_2026-12-04.json"
MOVE = "move forward to any Transit Station or Railroad on your track, pay no rent, and change tracks on your next turn. If you pass a Pay Corner, collect your income."
HELD_RULE = "Held: keep until needed (or expired); play on your turn instead of rolling: " + MOVE
FORCED_RULE = "Forced: you cannot choose when to use it. It goes off the next time you reach a track crossing; you still choose which way to go, or to go straight, and then you " + MOVE.replace("move forward", "are carried forward", 1)
CARDS = [
    ("The Early Train", "The train arrived early. It was the one you needed. It has never happened before and will never happen again.", HELD_RULE, "held"),
    ("The Token in Your Pocket", "You kept it for three weeks, patting your pocket. It is the most prepared you have ever been.", HELD_RULE, "held"),
    ("The Turnstile Respected You", "You put the coin in the slot and the gate opened. Of every machine you have ever used, this one respected you.", HELD_RULE, "held"),
    ("Commitment", "You bought a token for a train you did not know the destination of. You boarded anyway. This is called commitment.", FORCED_RULE, "travel"),
    ("The Wrong Conductor", "A conductor looked at your ticket and said 'this is the wrong train.' It was the right train. He was wrong. You are going anyway. Or was he?", FORCED_RULE, "travel"),
]


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    have = {c["title"] for c in ours}
    clash = [t for t, _c, _r, _k in CARDS if t in have]
    if clash:
        raise SystemExit(f"already exist: {clash}")
    shutil.copy(path, BACKUP)
    for title, caption, rule, kind in CARDS:
        ours.append({
            "title": title, "caption": caption, "rule": rule, "deck": "Travel Voucher", "kind": kind, "copies": 1,
            "status": "new 2026-12-04", "source": "Dad 2026-12-04 2:22 PM and 2:28 PM",
            "aether": "One of six Transit Tokens: three held, three forced at the next crossing (the sixth, a forced one, waits on a new caption). Open: how a forced token is triggered at a crossing, and what happens if you never reach one.",
        })
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"added {len(CARDS)} Transit Tokens")


if __name__ == "__main__":
    main()
