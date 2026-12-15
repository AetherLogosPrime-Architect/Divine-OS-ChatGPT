"""Three cards Dad approved on 2026-12-03 (Aria): Free Bus Day (Community Chest), Drunken Binge and You Called It (Shenanigans, solo).

Dad: yes to the Community Chest idea (everyone's Bus gives both choices); yes, You Called It reuses the secret-pick element that The
Rumour Mill and Election Day already need; Drunken Binge is his own name for the dice-reading-backwards card.
Held back until Dad says yes: Instant Replay and The Lucky Socks. Run once; keeps a backup and refuses to run twice.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_bus_binge_called_2026-12-03.json"
CARDS = [
    {"title": "Free Bus Day", "caption": "The mayor made all the buses free. Nobody asked where they go.",
     "rule": "For one round, every player who rolls a Bus icon on the Speed die gets BOTH choices: they take a Travel Voucher AND go to the nearest Chance, Community Chest, Shenanigans or Shady Business square.",
     "aether": "Dad 3:49 PM, Community Chest: reaches every player. Uses the Speed die, which no card touched before. Aether: how a round is counted when five or six players are seated.",
     "deck": "Community Chest"},
    {"title": "Drunken Binge", "caption": "Last night involved a karaoke machine and a decision you do not remember making. The dice look different today.",
     "rule": "On your next roll, every die counts as its opposite face: a 1 is a 6, a 2 is a 5, a 3 is a 4.",
     "aether": "Dad's title. Solo card. Open: does the Speed die follow it too? Aria's reading: the two normal dice only.",
     "deck": "Shenanigans"},
    {"title": "You Called It", "caption": "You said it out loud. Now you have to live with it.",
     "rule": "Before your next roll, the game asks you to pick a total from 2 to 12, in secret. If your roll matches it exactly, collect $200; if it does not, pay $50 to the Pool.",
     "aether": "Dad 3:35 PM: approved because it reuses the secret-pick input The Rumour Mill and Election Day already need. Solo card.",
     "deck": "Shenanigans"},
]


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    titles = {c["title"] for c in ours}
    clash = [c["title"] for c in CARDS if c["title"] in titles]
    if clash:
        raise SystemExit(f"already exist: {clash}")
    shutil.copy(path, BACKUP)
    for c in CARDS:
        ours.append({**c, "kind": "play_now", "status": "revised 2026-12-03", "source": "Dad 2026-12-03 3:49 PM"})
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"added {len(CARDS)} cards")


if __name__ == "__main__":
    main()
