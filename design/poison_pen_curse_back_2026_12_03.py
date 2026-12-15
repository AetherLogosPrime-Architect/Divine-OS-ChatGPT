"""Poison Pen Letter gets a curse back, 2026-12-03 7:05 PM (Aria). Run once; keeps a backup and refuses to run twice.

Dad: it is super powerful, so it needs a curse back on the other player (the user) or a nerf. Added: the letter is traced back, so
the next rent the user pays is doubled too. The rest of the held-and-hidden group he called good as it stands. Time Out is not changed
here: he said it is really an extra turn for the winner and may need rewriting; options are offered in the conversation.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_poison_pen_2026-12-03.json"


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    card = next((c for c in ours if c["title"] == "Poison Pen Letter"), None)
    if card is None:
        raise SystemExit("Poison Pen Letter not found")
    shutil.copy(path, BACKUP)
    card["rule"] = (
        "Held and hidden. Play it at any time and name a rival: the next rent they pay is doubled, and the one after that is only 25%. "
        "But the letter is traced back to you: the next rent you pay is doubled too."
    )
    card["kind"] = "hidden"
    card["aether"] = (
        "Dad 7:05 PM: powerful, so it needs a curse back on the user. Aria's version: the user's next rent is doubled as well. "
        "Open: the 25% on the rival's second rent, which is a relief and may undercut the curse; and the same cap question as Bad Reference."
    )
    card["status"] = "revised 2026-12-03"
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print("Poison Pen Letter now carries a curse back")


if __name__ == "__main__":
    main()
