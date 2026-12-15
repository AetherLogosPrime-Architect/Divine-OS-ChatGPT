"""The four shops and the car upgrade, 2026-12-03 10:18 PM (Aria). Run once; keeps a backup and refuses to run twice.

Dad's rulings: the shops are held AND hidden and private (nobody sees the rolls or the price, only that an item was bought); the shelf has
12 slots reached by browsing (one die for the first offer; a second die adds to it for the next; declining costs a fee smaller than the
cheapest item, or none); sell-back at 75%; a Travel Voucher for haggling (four offers in all); item and trap cards belong to the shops;
cars are for everyone and carry their own risk; the Sports Car keeps three dice but is upgraded (no lost turn on a breakdown; on triples
roll a die for a 60/40 getaway from the police, and the triples roll still ends the turn after you move). Last Call is a held hidden
item: if you cannot afford it, you cannot use it. Shelves and wording are Aria's drafts; every price and the fee are Aether's.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_four_shops_2026-12-03.json"
STAMP = "revised 2026-12-03"

HOW = ("Held and hidden: keep it face down. Play it on your turn, in private: roll one die and look at the shelf item with that number. "
       "Take it, paying its price (mortgaging if you must; if you cannot pay, you cannot buy it) and you are done, or browse: roll a second "
       "die and look at the item numbered the TOTAL of both dice. Take it, or decline and pay the browsing fee. Nobody else sees your rolls or "
       "the items; the table only sees that you bought one, never what it cost. Or, instead of buying, sell one held item back for 75% of its "
       "value. Spend a Travel Voucher to haggle: four offers instead of two. ")
SHELVES = {
    "The Pawn Shop": ("Chance", "1 a Travel Voucher; 2 a Do-Over; 3 a Pickpocket; 4 a Hammer; 5 an Employee; 6 a lottery ticket; 7 a Taxi; "
                      "8 a Toll Booth; 9 the Gun; 10 a Teleporter; 11 a Car; 12 a Sports Car."),
    "The Curiosity Shop": ("Shenanigans", "1 a Do-Over; 2 Copycat; 3 Wrong Side of the Road; 4 a Treasure Map; 5 Rigged Market; 6 Uno Reverse; "
                           "7 a Mystery Box; 8 the Fun House Mirror trap; 9 the Revolving Door trap; 10 the Haunted House trap; 11 the Quicksand trap; 12 a Teleporter."),
    "The Back Room": ("Shady Business", "1 a Pickpocket; 2 a Hammer; 3 Counter-Offer; 4 the Speed Bump trap; 5 the Road Works trap; "
                      "6 the Wrong Way Sign trap; 7 the Toll Booth trap; 8 the Lost Luggage trap; 9 the Spotlight trap; 10 the Squatters trap; "
                      "11 the Barrier trap; 12 the Gun."),
    "The Thrift Store": ("Community Chest", "1 a Travel Voucher; 2 a Do-Over; 3 Last Call; 4 Counter-Offer; 5 a Treasure Map; 6 a lottery ticket; "
                         "7 a Taxi; 8 a Public Works card; 9 an Employee; 10 a Get Out of Jail Free card; 11 a Car; 12 a Teleporter."),
}
CAPTIONS = {
    "The Pawn Shop": "Everything on the shelf is \"as is.\" The man behind the counter will not say what \"is.\"",
    "The Curiosity Shop": "The sign says OPEN. The owner says it is a matter of opinion.",
    "The Back Room": "You were not supposed to find this door. The door was not supposed to find you.",
    "The Thrift Store": "A volunteer in a name tag is pricing everything with a sticker gun and a smile.",
}
CAR = ("Item, $3000: a permanent extra die; all three dice count for movement and for doubles. Three doubles in a turn and the car breaks down: "
       "you lose your turn and pay $200 for repairs. Triples and it is impounded: you go to Jail and lose the car. Anyone may own one.")
SPORTS_CAR = ("Item, $8000: like a Car, still three dice, but upgraded. A breakdown after three doubles costs you no turn. On triples you roll a "
              "die for a getaway from the police (about 60/40 in your favour: 1-4 you get away); either way the triples roll ends your turn "
              "after you move. Anyone may own one.")
LAST_CALL = ("Held and hidden. After the last bid in an auction, play it to steal the auction from the highest bidder: you win it and pay their "
             "full price plus $10. If you cannot afford it, you cannot use it.")


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    by = {c["title"]: c for c in ours}
    new_shops = [t for t in SHELVES if t != "The Pawn Shop"]
    missing = [t for t in ("The Pawn Shop", "Last Call", "Car", "Sports Car") if t not in by]
    clash = [t for t in new_shops if t in by]
    if missing or clash:
        raise SystemExit(f"cannot apply: missing {missing}, already present {clash}")
    shutil.copy(path, BACKUP)
    note = ("Dad 10:18 PM: held and hidden, private. Aether: every item's price; the browsing fee (smaller than the cheapest item, or none); how "
            "four offers work when a Travel Voucher is spent (Aria's suggestion: die, two dice, die, two dice); which items may be owned twice "
            "(see the draft); where the shop squares go (Dad: one or two on the board).")
    for title, (deck, shelf) in SHELVES.items():
        rule = HOW + "The shelf: " + shelf
        if title in by:
            by[title].update({"rule": rule, "caption": CAPTIONS[title], "kind": "hidden", "aether": note, "status": STAMP})
        else:
            ours.append({"title": title, "caption": CAPTIONS[title], "rule": rule, "aether": note, "deck": deck, "kind": "hidden",
                         "status": STAMP, "source": "Dad 2026-12-03 10:18 PM"})
    by["Last Call"].update({"kind": "hidden", "rule": LAST_CALL, "status": STAMP})
    by["Car"]["rule"] = CAR
    by["Car"]["status"] = STAMP
    by["Sports Car"]["rule"] = SPORTS_CAR
    by["Sports Car"]["status"] = STAMP
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"updated The Pawn Shop, added {len(new_shops)} shops, updated Last Call, Car and Sports Car")


if __name__ == "__main__":
    main()
