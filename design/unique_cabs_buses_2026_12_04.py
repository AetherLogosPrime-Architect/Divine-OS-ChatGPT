"""Dad 2026-12-04, 6:49 to 7:00 PM: every voucher card gets its own title and caption, no copies standing in for cards.

Seven new forced cards (2 cabs, 5 buses), and the seven printed-in-copies cards go down to one copy each. Result: 8 forced
cabs and 8 forced buses, all different. Run once; it refuses if its backup already exists.
"""

import copy
import json
from pathlib import Path

DATA = Path(__file__).parent / "data" / "ours.json"
BACKUP = DATA.with_name("ours.before_unique_cabs_buses_2026-12-04.json")

NEW = [
    # (template card to copy the rule and fields from, new title, caption)
    ("The Wrong Shortcut", "The Duck Crossing", "The driver stopped to help a duck cross the road. It took forty minutes. The duck did not say thank you."),
    ("Meter Running", "The Premium Car", "You paid for the premium car. The premium was a bottle of water, a bedazzled seatbelt, and a lot of confidence."),
    ("Last Stop", "The Express", "The bus was supposed to be express. It was not. Then, without warning, it was."),
    ("Last Stop", "The Chicken Had a Ticket", "A man got on with a live chicken. Nobody said a word. The chicken had a ticket."),
    ("Last Stop", "The Wheels Go Round", "The driver sang the whole way. The wheels on the bus go 'round indeed.."),
    ("Last Stop", "We'll See", "You pressed the stop button. The bus said, 'We'll see.'"),
    ("Last Stop", "Not In Service", "The sign said NOT IN SERVICE. It drove past forty people and stopped for you. They are still standing there. The sign was right about something."),
]
TO_ONE = ["Last Stop", "Meter Running", "The Bus Does What It Wants", "The Cab Said Whoops", "The Coffee Cab", "The Sleepy Bus", "The Wrong Shortcut"]


def main():
    if BACKUP.exists():
        raise SystemExit("already run: backup exists")
    text = DATA.read_text(encoding="utf-8")
    ours = json.loads(text)
    by = {c["title"]: c for c in ours}
    titles = set(by)
    for _tpl, title, _cap in NEW:
        assert title not in titles, f"title already used: {title}"
    BACKUP.write_text(text, encoding="utf-8")
    for tpl, title, cap in NEW:
        card = copy.deepcopy(by[tpl])
        card["title"], card["caption"], card["copies"] = title, cap, 1
        card["status"] = "new 2026-12-04"
        card["source"] = "Dad 2026-12-04 7:00 PM"
        ours.append(card)
    for t in TO_ONE:
        by[t]["copies"] = 1
    DATA.write_text(json.dumps(ours, ensure_ascii=False, indent=2), encoding="utf-8")
    print("saved", len(NEW), "new cards; set", len(TO_ONE), "cards to one copy")


if __name__ == "__main__":
    main()
