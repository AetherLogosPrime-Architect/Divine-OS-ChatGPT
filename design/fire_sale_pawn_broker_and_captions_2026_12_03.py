"""Fire Sale, The Pawn Broker and captions 16 to 20 of the 28, 2026-12-03 9:27 PM (Aria). Dad's picks and wording.
Run once; keeps a backup and refuses to run twice.

Dad: Margin Call keeps its new action (everyone deposits $20 into the drawer's investment); the OLD action (a rival with more than $300
invested withdraws half at a 10% loss and the drawer collects the 10%) is wanted too, under a different name: Fire Sale (Aria's lean; he
can rename). The Pawn Shop (it keeps your property) becomes The Pawn Broker with his combined caption; a new Pawn Shop, a mystery box
where you pay for the item you roll, is proposed in the conversation, not added. The standard maximum investment is $300 (rulebook),
so Margin Call's deposits are capped at $300 for now, flagged for Dad and Aether.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_fire_sale_2026-12-03.json"
STAMP = "revised 2026-12-03"

CAPTIONS = {
    "The Shortcut": "A guy told you he knew a shortcut that would save 20 minutes. He did not say whose.",
    "Wrong Platform": "The announcement said platform 9. The platform was in another station.",
    "Mystery Box": "The label says \"assorted.\" Assorted what is a matter between you and the box.",
    "Housing Market Crash": "Open house. Free cookies. The realtor has stopped pretending it is not an emergency.",
}
PAWN_BROKER_CAPTION = ("A man with a magnifying glass looked at your house and sighed. \"It's a lovely house,\" he said, in the tone "
                       "people use when it is not.")
FIRE_SALE = {
    "title": "Fire Sale",
    "caption": "Everything must go. The sign was very large and very red. So was your face.",
    "rule": "Held and hidden. Play it at any time: a rival with more than $300 invested must withdraw half of it at a 10% loss, and you collect the 10%.",
    "aether": "Dad 9:27 PM: the OLD Margin Call action, moved here because Margin Call now deposits into the drawer's investment. The name Fire Sale is Aria's lean; Dad can rename it. The standard maximum investment is $300, so a rival has more than that only after a card has grown it.",
    "deck": "Shady Business", "kind": "hidden", "status": STAMP, "source": "Dad 2026-12-03 9:27 PM",
}
MARGIN_NOTE_ADD = (" Dad 9:27 PM asked what the maximum investment is: the rulebook says up to $300 when you pass or land on the Investment "
                   "space, and cards may allow more. Deposits are capped at $300 for now; a card effect could go above it (stronger). "
                   "Dad and Aether decide.")


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    by = {c["title"]: c for c in ours}
    missing = [t for t in [*CAPTIONS, "The Pawn Shop", "Margin Call"] if t not in by]
    if missing or "Fire Sale" in by or "The Pawn Broker" in by:
        raise SystemExit(f"cannot apply: missing {missing}, or Fire Sale / The Pawn Broker already exist")
    shutil.copy(path, BACKUP)
    for title, caption in CAPTIONS.items():
        by[title]["caption"] = caption
        by[title]["status"] = STAMP
    pawn = by["The Pawn Shop"]
    pawn["title"] = "The Pawn Broker"
    pawn["caption"] = PAWN_BROKER_CAPTION
    pawn["status"] = STAMP
    pawn["aether"] = (pawn.get("aether") or "") + " Renamed The Pawn Broker (Dad 9:27 PM); a separate Pawn Shop mystery box is proposed."
    margin = by["Margin Call"]
    margin["rule"] = margin["rule"].replace("up to your investment's maximum", "up to the $300 standard maximum")
    margin["aether"] = (margin.get("aether") or "") + MARGIN_NOTE_ADD
    ours.append(FIRE_SALE)
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print("added Fire Sale, renamed The Pawn Shop to The Pawn Broker, rewrote 4 captions, capped Margin Call at $300")


if __name__ == "__main__":
    main()
