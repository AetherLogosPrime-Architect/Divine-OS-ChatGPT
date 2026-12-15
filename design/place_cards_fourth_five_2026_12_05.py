"""The fourth five new place cards, and Herengracht takes your bike, 2026-12-05 (Aria). Run once; backup; refuses twice.

Dad, 11:35 to 11:44 AM: "yes lets do the next 5". Picks: Paradeplatz B (C kept as the alternate, A in other_tries); Oxford Street B;
Via dei Condotti with his line "Faith did not look right" (my line kept as the alternate); Strandvaegen replaces the Amsterdam
Prinsengracht idea because Herengracht already has the bike-in-the-canal joke (and he wants Herengracht to TAKE your bike, since people
lose bikes there; something else on another place will give a bike); Fika A with the cinnamon bun added, "comedy gold"; Madrid still needs work
(the situation: Spaniards eat dinner around ten at night, so a visitor who is hungry at seven finds the kitchens closed). The bike item
(2 dice then a single die, cheaper than a car, taken by jail, stealable) is Dad's idea and is not built yet.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_place_cards_four_2026-12-05.json"
BUY = " If the property is unowned, you may buy it as normal."
HEREN_TITLE = "Herengracht (Amsterdam), The Bicycle"
HEREN_OLD = "Advance as normal; on a 1 you fall in and pay $50; any other roll finds you a bike, a Travel Voucher."
HEREN_NEW = ("Advance as normal; roll a die. On 1-4 your bike goes into the canal: if you hold a Bike it goes back to its pile, "
             "and if you hold none the city bills you $50 for the one you almost parked. On 5-6 you catch it just in time and lose nothing.")
# (title, caption, alt_caption, other_tries, rule, roll_type, status)
CARDS = [
    ("Strandvägen (Stockholm), The Fika",
     "In Sweden everything can wait until the coffee and the cinnamon bun are finished. Including you. Including your emergency.",
     "You asked a Swede for help. He said 'after fika.' That was an hour ago. The cinnamon bun is not even half gone.",
     ["Swedes are famously calm. This is because nothing, ever, has been more urgent than coffee."],
     "Advance as normal; before you pay any rent, roll a die. On 1-2 you interrupted the fika: lose your next turn and pay rent as normal. "
     "On 3-5 you are invited to sit down: pay $15 for the coffee and the bun and no rent is due. "
     "On a 6 the whole table adopts you: no rent is due and every other player gives you $10 for the bun." + BUY,
     "range", "new 2026-12-05, Dad 11:44 AM: caption A 'comedy gold' with the cinnamon bun added; dice liked"),
    ("Calle de Alcalá (Madrid), The Late Dinner",
     "You asked for a table at seven. The waiter said dinner starts at ten and asked if you were feeling alright.",
     None,
     ["Every restaurant in Madrid is empty at eight, and every restaurant in Madrid is closed. Both of these are true.",
      "At seven the city said dinner was 'soon.' At nine it said it again. The locals are not worried."],
     "Advance as normal; before you pay any rent, roll a die. On 1-3 the kitchen is not open: lose your next turn waiting, then pay rent as normal. "
     "On 4-5 you find a bar serving tapas: pay half rent. On a 6 the owner waves you to the family table: no rent is due and you collect $100." + BUY,
     "range", "new 2026-12-05, caption open: Dad 11:44 AM wanted the custom (dinner at ten) conveyed; dice weighted instead of a free choice"),
    ("Oxford Street (London), The Sale",
     "The sale started at nine. By nine-oh-one you were carried four shops past the one you wanted, by people who were also being carried.",
     "You can't stop on Oxford Street. You can only decide which shop the crowd lets you into.",
     ["Nobody on Oxford Street is walking. Everyone is being moved by everyone else, and every one of them says they're just popping in."],
     "Advance as normal; before you pay any rent, roll a die. On 1-2 you pay Oxford Street's rent as normal, then the crowd carries you back three spaces; "
     "the space you are carried to has no effect: no rent, no buying, no card. On 3-4 you pay rent as normal. On 5-6 you find the one bargain: no rent is due and you collect $50." + BUY,
     "range", "new 2026-12-05, Dad 11:35 AM leaned B; rent rule: pay the street you landed on, the space you are carried back to has no effect (Aria's answer, to confirm)"),
    ("Paradeplatz (Zurich), The Numbered Account",
     "You asked the banker how much was in your account. He said he was not able to discuss that. It was your account.",
     "You asked for a statement. He said it was the bank's policy not to say. About your money. To you.",
     ["The Swiss are famous for keeping a secret. You are about to find out you are the person it's being kept from."],
     "Advance as normal; before you pay any rent, you may deposit $100 to $500 with the bank, then roll a die. On 1-2 the bank cannot discuss where it went, and you never see it again. "
     "On 3-4 you get it back. On 5-6 you get it back plus the same amount as interest, and the bank cannot tell you why. Then pay rent as normal." + BUY,
     "deposit", "new 2026-12-05, Dad 11:35 AM loved B or C, loved the dice ('another casino square')"),
    ("Via dei Condotti (Rome), The Crossing",
     "Crossing a Roman street is an act of faith. You looked left. Faith did not look right.",
     "Crossing a Roman street is an act of faith. You looked left. Faith does not look left.",
     ["The only way to cross a Roman street is to walk slowly and never look. You looked. A scooter now has a story about you."],
     "Advance as normal; before you pay any rent, roll a die. On 1-2 you hesitate: the scooters honk, you lose your next turn on the curb, and you pay rent as normal. "
     "On 3-4 pay rent as normal. On 5-6 you cross on faith: no rent is due, and the scooters part for you, so move ahead two spaces." + BUY,
     "range", "new 2026-12-05, caption by Dad 11:35 AM ('Faith did not look right')"),
]


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    by = {c["title"]: c for c in ours}
    clash = [c[0] for c in CARDS if c[0] in by]
    heren = by.get(HEREN_TITLE)
    if clash or heren is None or heren["rule"] != HEREN_OLD:
        raise SystemExit(f"clash {clash}; Herengracht as expected: {heren is not None and heren['rule'] == HEREN_OLD}; nothing changed")
    shutil.copy(path, BACKUP)
    heren["rule"] = HEREN_NEW
    heren["status"] = "changed 2026-12-05, Dad 11:44 AM: it takes your bike, since people lose bikes there"
    for title, caption, alt, others, rule, kind, status in CARDS:
        card = {"title": title, "caption": caption, "rule": rule, "deck": "unassigned", "kind": "place_card",
                "roll_type": kind, "status": status, "source": "Dad 2026-12-05 11:35 AM",
                "aether": "Fourth five of the places without a card. Open: tune each roll against the property's rent; facts about each real place are unchecked."}
        if alt:
            card["alt_caption"] = alt
        if others:
            card["other_tries"] = others
        ours.append(card)
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"added {len(CARDS)} place cards; Herengracht now takes your bike")


if __name__ == "__main__":
    main()
