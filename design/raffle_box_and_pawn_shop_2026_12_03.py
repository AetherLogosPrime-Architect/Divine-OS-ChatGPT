"""The Raffle Box (Community Chest) and The Pawn Shop (Chance), 2026-12-03 9:43 PM (Aria). Run once; keeps a backup; refuses to run twice.

Dad: yes to a Community Chest mystery box, with a 2 that gives an Employee and a 4 that gives a lottery ticket (a Roll Three card);
yes to a Pawn Shop that is a mystery box where you PAY for the item you roll, even if you must mortgage; other items there too, like
traps; if you cannot afford it the shopkeeper kicks you out and charges $100 for wasting his time. The shelf below is Aria's first
draft (two dice, rarer items at the ends); prices and the item cards (Gun, Pickpocket, Loaded Dice) are for Dad and Aether.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_raffle_box_2026-12-03.json"
STAMP = "revised 2026-12-03"
CARDS = [
    {"title": "The Raffle Box",
     "caption": "The neighborhood raffle's prize was a box. The box has been passed around since March.",
     "rule": "Every player rolls a die and opens a box of their own: 1 a Travel Voucher; 2 an Employee card; 3 $100 from the Bank; 4 a lottery ticket (a Roll Three card); 5 a Public Works card; 6 a Get Out of Jail Free card.",
     "aether": "Dad 9:43 PM: the Community Chest mystery box, with his 2 (Employee) and 4 (lottery ticket). Reaches every player. If a pile is empty, take the next one up (Aria's guess).",
     "deck": "Community Chest", "kind": "play_now", "status": STAMP, "source": "Dad 2026-12-03 9:43 PM"},
    {"title": "The Pawn Shop",
     "caption": "Everything on the shelf is \"as is.\" The man behind the counter will not say what \"is.\"",
     "rule": ("Held. Play it on your turn: roll two dice for the item on the shelf: 2 a Car; 3 Loaded Dice; 4 the Gun; 5 the Barrier; 6 a trap of "
              "your choice; 7 a Travel Voucher; 8 an Employee; 9 a lottery ticket (a Roll Three card); 10 a Pickpocket; 11 a Public Works card; "
              "12 a share of your choice. You must pay its price, mortgaging property if you have to. If you still cannot pay, the shopkeeper "
              "kicks you out and charges you $100 for wasting his time."),
     "aether": ("Dad 9:43 PM: a mystery box where you pay for what you roll, even if you must mortgage. Aria's first shelf: the rare, dear items "
                "at the ends of the two-dice curve (Car at 2, Loaded Dice at 3, Gun at 4) and the common cheap ones in the middle (Travel Voucher "
                "at 7). Prices are Aether's. The Gun, Pickpocket and Loaded Dice are item cards from Dad's 11-28 shop idea, defined in the draft, "
                "not yet in the data. The $100 kick-out charge is Dad's idea for the Car, applied to every item."),
     "deck": "Chance", "kind": "held", "status": STAMP, "source": "Dad 2026-12-03 9:43 PM"},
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
    ours.extend(CARDS)
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"added {len(CARDS)} cards")


if __name__ == "__main__":
    main()
