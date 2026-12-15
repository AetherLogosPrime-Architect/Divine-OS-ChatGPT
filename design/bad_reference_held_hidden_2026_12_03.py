"""Bad Reference becomes a held, hidden card with a new caption, 2026-12-03 6:51 PM (Aria). Run once; keeps a backup and refuses to run twice.

Dad: the caption was about a landlord taking your word about someone else, so it has to change; and it should be a held hidden card
so you can use it at the right time. Using it when the rival lands on the most expensive property is your own risk, because the
curse is a serious one and its counter-curse on the user must be equally powerful. The caption is Aria's first try, for him to confirm.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_bad_reference_held_2026-12-03.json"


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    card = next((c for c in ours if c["title"] == "Bad Reference"), None)
    if card is None:
        raise SystemExit("Bad Reference not found")
    shutil.copy(path, BACKUP)
    card["caption"] = "You called the bank and said you had heard things. The bank did not ask what."
    card["kind"] = "hidden"
    card["rule"] = (
        "Held and hidden: keep it face down until you play it. Play it at any time and name a rival. The next property that rival buys, "
        "whenever that is, costs double. The next time you land on that property, you owe double its rent, whatever stands on it by "
        "then: bare rent, houses or a hotel."
    )
    card["aether"] = (
        "Dad 6:51 PM: held and hidden so it can be played at the right moment; playing it just as a rival lands on a very expensive "
        "property is the player's own risk, since the curse is serious (a poor player could not buy anything, or be crippled) and the "
        "counter-curse on the user must be as strong. Open: windows for when it may be played, once or every landing for the double "
        "rent, and a cap on the doubled rent (the dearest rent on the boards is $6,500 with a skyscraper, so doubled is $13,000 against "
        "$5,000 of starting cash). Dad: it can always be adjusted."
    )
    card["status"] = "revised 2026-12-03"
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print("Bad Reference is now a held hidden card with a new caption")


if __name__ == "__main__":
    main()
