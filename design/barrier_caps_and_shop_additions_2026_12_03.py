"""The Barrier's caption, the Gun's ambulance, the one-use-per-target rule and the two Just Say NO cards in the Thrift Store,
2026-12-03 10:58 PM (Aria). Run once; keeps a backup and refuses to run twice.

Dad: the Barrier's two caption tries combined; an item may be used on a given player only once per turn per item, so the caps can be higher
(Aria suggests 3 for every one-use item, 2 for Loaded Dice); Not Today Satan and How about?.. no belong in the shops (Thrift Store slots 4 and 5,
Aria's placement); the Gun loses its hospital (Dad, 9:43 PM).
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_barrier_caps_2026-12-03.json"
BARRIER_CAPTION = "A single orange cone, placed with total confidence. It says ROAD CLOSED. It does not say why. It does not need to."
GUN_RULE = ("One-use item: shoot a player in your lane. They lose a turn; the ambulance drops them in a back alley and they teleport to a random "
            "square on the board, without triggering that square.")
RULE_NOTE = (" Dad 10:50 PM: an item may be used on a given player only once per turn per item (you can pickpocket and shoot someone, but not "
             "pickpocket them twice), so the caps can be higher. Aria suggests a cap of 3 for every one-use item, 2 for Loaded Dice.")
OLD = "4 Counter-Offer; 5 a Treasure Map;"
NEW = "4 the \"How about?.. no\" card; 5 the \"Not today Satan\" card;"


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    by = {c["title"]: c for c in ours}
    missing = [t for t in ("The Barrier", "Gun", "The Thrift Store") if t not in by]
    if missing or OLD not in by["The Thrift Store"]["rule"]:
        raise SystemExit(f"cannot apply: missing {missing} or the Thrift Store shelf has changed")
    shutil.copy(path, BACKUP)
    by["The Barrier"]["caption"] = BARRIER_CAPTION
    by["The Barrier"]["status"] = "revised 2026-12-03"
    by["Gun"]["rule"] = GUN_RULE
    by["Gun"]["status"] = "revised 2026-12-03"
    by["Gun"]["aether"] = "Dad 9:43 PM: no hospital; the back-alley teleport replaces it." + RULE_NOTE
    shop = by["The Thrift Store"]
    shop["rule"] = shop["rule"].replace(OLD, NEW)
    shop["aether"] = (shop.get("aether") or "") + RULE_NOTE + " Dad 10:50 PM: the two Just Say NO cards (Not today Satan, How about?.. no) belong on the shelves; Aria put them in the Thrift Store at slots 4 and 5, replacing Counter-Offer and the Treasure Map there."
    shop["status"] = "revised 2026-12-03"
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print("Barrier caption, Gun ambulance, caps note and Thrift Store shelf applied")


if __name__ == "__main__":
    main()
