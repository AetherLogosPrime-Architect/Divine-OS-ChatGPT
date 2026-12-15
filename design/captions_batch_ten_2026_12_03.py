"""Margin Call rewritten, plus captions 11 to 15 of the 28 held-and-hidden cards, 2026-12-03 9:03 PM (Aria). Dad's picks and wording.
Run once; keeps a backup and refuses to run twice.

Margin Call keeps its name (Dad: it sounds like a legit card, just not the right actions): every other player must deposit $20 into
the drawer's investment, and the caption adds "Until today". Poaching Season: my first try. Bait and Switch: the extra rendition.
Time Out: his Mom line. Truth Serum: unchanged (he loves the original). Visiting Hours: his cousin Vinny.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_captions_batch_ten_2026-12-03.json"
CAPTIONS = {
    "Margin Call": "Your broker is calling. He has never once called with good news. Until today.",
    "Poaching Season": "The recruiter said \"no pressure.\" There was a great deal of pressure and a fruit basket.",
    "Bait and Switch": "It looked so much better in the picture. The picture was taken in 1987.",
    "Time Out": "Mom yells: \"EVERYBODY TO YOUR ROOMS NOW!! NO DESSERT!! DON'T MAKE ME COUNT TO THREE!\" You made her count to three.",
    "Visiting Hours": "Your cousin Vinny brought a cake. There was a file in the cake. It was also a very good cake.",
}
MARGIN_RULE = ("Held and hidden. Play it at any time: every other player must deposit $20 into your investment, up to your "
               "investment's maximum. A player who cannot pay deposits what they have. If you have no investment, the deposits start one.")
MARGIN_NOTE = ("Dad 9:03 PM: it sounds like a legit card, just with the wrong actions (the old one made a rival withdraw half of their "
               "investment at a 10% loss, which hurt the rival and paid the drawer). Now the call goes to everyone else, and the money goes "
               "into the drawer's investment. Open: the investment's maximum is the cap on what can be deposited; the fizzle when the "
               "drawer has no investment is Aria's. No curse back on the drawer yet; Dad can add one.")


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    by = {c["title"]: c for c in ours}
    missing = [t for t in CAPTIONS if t not in by]
    if missing:
        raise SystemExit(f"cards not found: {missing}")
    shutil.copy(path, BACKUP)
    for title, caption in CAPTIONS.items():
        by[title]["caption"] = caption
    by["Margin Call"]["rule"] = MARGIN_RULE
    by["Margin Call"]["aether"] = MARGIN_NOTE
    by["Margin Call"]["status"] = "revised 2026-12-03"
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"rewrote Margin Call and {len(CAPTIONS)} captions")


if __name__ == "__main__":
    main()
