"""Temple Square becomes The Pin Drop; South Street's 6 gets Dad's wording, 2026-12-05 (Aria). Run once; backup; refuses twice.

Dad, 11:09 AM: the owner collects $800 (their own $200 share becomes $200 off the rent); the pin drop caption is better, and
add growling to the stomach. The friendly-tour caption is kept as the alt_caption.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_pin_drop_2026-12-05.json"
OLD_TITLE = "Temple Square (Salt Lake City), The Choir Rehearsal"
NEW_TITLE = "Temple Square (Salt Lake City), The Pin Drop"
CAPTION = "The guide dropped a pin on the stage to prove you could hear it from the back row. Everybody could. They could also hear your stomach growling."
ALT = "A very nice young man asked where you were from. That was forty minutes ago."
OLD_SS = "the owner's own share is free. Each of the others pays the owner their share."
NEW_SS = "the owner's own share simply comes off the rent. Each of the others pays the owner their share."


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    temple = next(c for c in ours if c["title"] == OLD_TITLE)
    south = next(c for c in ours if c["title"].startswith("South Street (Philadelphia)"))
    if OLD_SS not in south["rule"]:
        raise SystemExit("South Street rule not as expected; not changing anything")
    shutil.copy(path, BACKUP)
    temple["title"] = NEW_TITLE
    temple["caption"] = CAPTION
    temple["alt_caption"] = ALT
    temple["status"] = "new 2026-12-05, Dad 11:09 AM picked the pin drop and asked for growling"
    south["rule"] = south["rule"].replace(OLD_SS, NEW_SS)
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print("Temple Square is The Pin Drop; South Street wording set")


if __name__ == "__main__":
    main()
