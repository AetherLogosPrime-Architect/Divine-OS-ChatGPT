"""Choice against dice on the cabs and the Rideshares, 2026-12-04 (Aria). Run once; backup; refuses to run twice.

Dad, 3:55 PM: cabs are solo, never shared. Held cab: you choose 1 to 3 spaces forward or back. Forced cab: the die is weighted, a roll of
1-2 moves 1, "2-4" (read as 3-4) moves 2, and 5-6 moves 3. Rideshare: "up to 6 spaces"; the forced one rolls the die for you, the held one
you select the pip. Captions stay (only the rules change). Types: one held cab type and two forced types (forward and back); the Rideshare
stays held (one back, one ahead) and forced (two back, two ahead).
The passenger rule is Dad's proposal, not yet fully ruled: any other player may pay the player $50 to ride along and move the same number
of spaces from their own place; two seats; more than two want in: sealed bids, a tie goes to rock paper scissors, the winning bids go to the
player, and anything above $200 goes to the Pool (Aria's recommendation). For a forced Rideshare, others decide before the roll.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_rules_dice_choice_2026-12-04.json"
HELD_CAB = "Held: keep until needed (or expired); play on your turn instead of rolling: move forward or back 1, 2 or 3 spaces, your choice. Can be combined with other vouchers."
FORCED_CAB = "Forced: drawn and played at once, not kept. Roll a die: on 1-2 move {d} 1 space; on 3-4 move {d} 2 spaces; on 5-6 move {d} 3 spaces."
SEATS = ("Other players may pay you $50 to ride along and move the same number of spaces from their own place. There are two passenger seats; if more "
         "than two want in, everyone shows money at once, the two highest bids ride (a tie goes to rock paper scissors), the winning bids go to you, and "
         "anything above $200 goes to the Pool.")
HELD_RIDE = "Held: keep until needed (or expired); play on your turn instead of rolling: choose a number from 1 to 6 and move {d} that many spaces. Announce the number first; then other players decide. " + SEATS + " Can be combined with other vouchers."
FORCED_RIDE = "Forced: drawn and played at once, not kept. Before you roll, other players decide whether to ride along. " + SEATS + " Then roll a die and move {d} that many spaces."
HELD_CABS = ["Flagged It Down", "Go Back? Maybe.", "The Stove", "The Good Seats"]
FORCED_CABS = {"The Cab Said Whoops": "back", "The Coffee Cab": "ahead", "The Wrong Shortcut": "back",
               "Meter Running": "ahead", "The Scenic Route": "back", "Three Turns You Didn't Ask For": "ahead"}
RIDES = {"Turn Around": ("held", "back"), "The Held Rideshare, Ahead": ("held", "ahead"), "The Better Offer": ("forced", "back"),
         "The Meter Did Not Care": ("forced", "back"), "The Route the App Did Not Recommend": ("forced", "ahead"), "Are You Kevin?": ("forced", "ahead")}


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    by = {c["title"]: c for c in ours}
    wanted = HELD_CABS + list(FORCED_CABS) + list(RIDES)
    missing = [t for t in wanted if t not in by]
    if missing:
        raise SystemExit(f"missing: {missing}")
    shutil.copy(path, BACKUP)
    for t in HELD_CABS:
        by[t]["rule"] = HELD_CAB
    for t, d in FORCED_CABS.items():
        by[t]["rule"] = FORCED_CAB.format(d=d)
    for t, (kind, d) in RIDES.items():
        by[t]["rule"] = (HELD_RIDE if kind == "held" else FORCED_RIDE).format(d=d)
        by[t]["aether"] = (by[t].get("aether", "") + " Rule 2026-12-04: Rideshare is the shared ride (passengers may pay $50 to ride along; two seats; sealed bids if more want in). Open: the cap on bids, and whether the forced die is up to 6.").strip()
    for t in list(FORCED_CABS) + HELD_CABS:
        by[t]["aether"] = (by[t].get("aether", "") + " Rule 2026-12-04: cabs are solo (never shared). Held cabs: you choose 1-3, forward or back. Forced cabs: a weighted die (1-2 moves 1, 3-4 moves 2, 5-6 moves 3); the distance on the old card is now only flavor.").strip()
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"rewrote the rules on {len(HELD_CABS)} held cabs, {len(FORCED_CABS)} forced cabs and {len(RIDES)} Rideshares")


if __name__ == "__main__":
    main()
