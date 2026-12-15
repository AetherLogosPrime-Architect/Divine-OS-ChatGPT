"""The second five new place cards, 2026-12-04 (Aria). Run once; backup; refuses to run twice.

Dad, 1:07 PM: Pritzker Pavilion caption A; the Casino is a wager of $100 to $2000 (win: your money doubles and you leave 20% as a
tip; lose: you lose the wager but the room is comped); the Traffic Light caption A, with the yellow outcome now half rent AND lose
a turn (stuck at the light); the Museum Queue caption A; the Madison Avenue caption is the original joined with C.
Also tags every place card made today with its roll kind (the small toolbox Aether builds once): doubles, duel, named_number,
range, choice, odd_even_wager, traffic_light, roll_twice_keep_lower.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_place_cards_two_2026-12-04.json"
BUY = " If the property is unowned, you may buy it as normal."
CARDS = [
    ("Pritzker Pavilion (Chicago), The Free Concert",
     "You came for the free concert. You brought a blanket. So did four thousand other people.",
     "Advance as normal; before you pay any rent, roll a die: on 1-3 the lawn is packed and you cannot get through, so you pay rent as normal; on 4-5 you slip in through the back and pay half rent; on a 6 the owner is stuck at the front row and no rent is due." + BUY,
     "range"),
    ("Place du Casino (Monaco), The Roulette Table",
     "You walked in with a plan. The wheel had a different one.",
     "Advance as normal; before you pay any rent, you may place a wager of $100 to $2,000 of your cash. Call odd or even, then roll a die. If you call it right, your money doubles (you win the amount you wagered) and you leave 20% of your winnings as a tip, then you pay rent as normal. If you call it wrong, you lose your wager, but the room is comped and no rent is due. If you place no wager, you pay rent as normal." + BUY,
     "odd_even_wager"),
    ("Potsdam Square (Berlin), The Traffic Light",
     "Europe's first traffic light stood here. Nobody has agreed on what yellow means since.",
     "Advance as normal; before you pay any rent, roll a die: on 1-2 the light is red and you pay rent as normal; on 3-4 it is yellow, you pay half rent and lose your next turn because you are stuck at the light; on 5-6 it is green and you are waved through with no rent." + BUY,
     "traffic_light"),
    ("Paseo del Prado (Madrid), The Museum Queue",
     "You went to see one painting. You were in the museum for four hours. The painting had left.",
     "Advance as normal; before you pay any rent, choose: skip the museum and pay rent as normal, or go in and roll a die. On 1-2 you get lost in the rooms, lose your next move, and pay the rent as normal. On 3-6 the owner is still in the queue outside and no rent is due." + BUY,
     "choice"),
    ("Madison Avenue (New York), The Pitch",
     "A man in a very good suit said 'let me stop you right there' and pitched you for an hour. They said it was 'a bold direction.' It was a bill.",
     "Advance as normal; before you pay any rent, roll two dice and keep the lower one: on 5-6 the owner is in a meeting and no rent is due; on 3-4 you pay rent as normal; on 1-2 you sit through the whole pitch and pay the rent plus $100 for the consultation." + BUY,
     "roll_twice_keep_lower"),
]
TAGS_EARLIER = {
    "Central Park (New York), The Carriage Ride": "doubles",
    "Beacon Street (Boston), The Rotary": "duel",
    "Jackson Square (New Orleans), The Fortune Teller": "named_number",
    "Downing Street (London), The Cat on the Step": "range",
    "The Embarcadero (San Francisco), The Ferry Building": "choice",
}


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    by = {c["title"]: c for c in ours}
    clash = [t for t, _c, _r, _k in CARDS if t in by]
    missing = [t for t in TAGS_EARLIER if t not in by]
    if clash or missing:
        raise SystemExit(f"already exist {clash}; missing {missing}")
    shutil.copy(path, BACKUP)
    for t, kind in TAGS_EARLIER.items():
        by[t]["roll_type"] = kind
    for title, caption, rule, kind in CARDS:
        ours.append({
            "title": title, "caption": caption, "rule": rule, "deck": "unassigned", "kind": "place_card", "roll_type": kind,
            "status": "new 2026-12-04", "source": "Dad 2026-12-04 1:07 PM",
            "aether": "Second five of the 168 places without a card. Each place card carries a roll_type (the toolbox to build once). Open: tune each roll against the property's rent; facts about each real place are unchecked." + (" The Casino: Dad's words 'you place a wager, up to $2000, ($100 minimum) and win you double your money and leave 20% as a tip if you lose you lose the money wagered but the room is comped'. Aria's reading: a win does NOT waive the rent (only a loss comps the room); to confirm with Dad." if kind == "odd_even_wager" else ""),
        })
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"added {len(CARDS)} place cards, tagged {len(TAGS_EARLIER)} earlier ones")


if __name__ == "__main__":
    main()
