"""The fifth five new place cards, 2026-12-05 (Aria). Run once; backup; refuses twice.

Punishment from Dad for letting the letter stamp sit unnoticed for eleven days ("you must create 5 more funny cards lol"). Dad's picks at 1:39 PM:
Paris A combined with C (his wording); Canberra A, dice perfect; Oslo A ("its only secret is what makes it funny"), collect $20 from each; Philadelphia A
(not the banjos line: "banjos have never asked to begin with"); The Bean needed redoing because he did not know what it was, and the dice made fairer:
a match is free rent, within 1 is half rent, 2 or more apart and the lower roller pays the winner. Aria's new Bean caption and the pay amount are open.
All amounts are placeholders to tune against rent; facts about each place are unchecked.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_place_cards_five_2026-12-05.json"
BUY = " If the property is unowned, you may buy it as normal."
# (title, caption, alt_caption, other_tries, rule, roll_type, status)
CARDS = [
    ("Rue de la Paix (Paris), The Phrasebook",
     "You practiced French for three weeks before getting on the plane. You ordered in French from the menu. The waiter heard it and replied in perfect English. Neither of you has recovered.",
     "You said 'bonjour.' He said 'hello.' It was the shortest argument in Paris, and you lost.",
     ["You spent three weeks learning French. He needed three words to decide you should not use it."],
     "Advance as normal; before you pay any rent, roll a die. On 1-2 you try your French: you accidentally order for the whole table, and pay $100 to the Pool on top of rent. "
     "On 3-4 you pay rent as normal. On 5-6 you are understood, the waiter is impressed, and no rent is due." + BUY,
     "range", "new 2026-12-05, Dad 1:39 PM: A combined with C in his words, dice solid"),
    ("Garema Place (Canberra), The Compromise",
     "Sydney and Melbourne both wanted to be the capital. So they built a third city, and both have been disappointed ever since.",
     "Canberra was built because two cities could not agree. It is the only place on earth where a compromise has a postcode.",
     ["Nobody in Canberra lives in Sydney's shadow or Melbourne's. They live in a committee's."],
     "Advance as normal; before you pay any rent, you and the owner each roll a die. Whoever rolls higher gets their way: the owner collects full rent, or you pay nothing. "
     "On a tie, both are equally disappointed and the rent is halved." + BUY,
     "duel", "new 2026-12-05, Dad 1:39 PM: A hilarious (most Americans think the capital is Sydney or Melbourne), dice perfect"),
    ("Bogstadveien (Oslo), The Price of a Beer",
     "A beer in Oslo costs fourteen dollars. Nobody complains. It is the country's biggest secret and its only one.",
     "Oslo hands out the Nobel Peace Prize. It has never given one to the tourist who paid fourteen dollars for a beer and said nothing.",
     ["You looked at the menu. You looked at your wallet. You asked if the water had a fee.",
      "You paid fourteen dollars for a beer. The locals said that was a good price. They were not smiling."],
     "Advance as normal; before you pay any rent, roll a die. On 1-5 you pay rent as normal plus a bill of $20 times the number you rolled, paid to the Pool. "
     "On a 6 it is free beer day: no rent, no bill, and each other player buys you a drink, so you collect $20 from each." + BUY,
     "range", "new 2026-12-05, Dad 1:39 PM: A is funny because it shrinks Oslo to its beer; collect $20 from each; Nobel alternate is Aria's (Oslo gives out the prize)"),
    ("Broad Street (Philadelphia), The Mummers",
     "Every New Year's Day, thousands of grown men put on feathers and sequins and march down Broad Street playing banjos. Nobody in Philadelphia finds this strange.",
     "They told you it was a parade. It was a thousand men in feathers, walking very slowly toward a banjo.",
     ["The parade has been going for over a hundred years. Nobody knows why. The banjos have stopped asking."],
     "Advance as normal; before you pay any rent, roll a die. On 1-2 you are swept into the parade: lose your next turn and pay rent as normal. "
     "On 3-4 you pay rent as normal. On 5-6 you march at the front, the owner is dressed as a peacock, and no rent is due." + BUY,
     "range", "new 2026-12-05, Dad 1:39 PM: A explains the parade and is a slight jab at Philadelphia; the banjos line is silly and not true"),
    ("Randolph Street (Chicago), The Bean",
     "A giant mirrored bean in the middle of Chicago. The artist called it Cloud Gate. Chicago won the naming vote.",
     "The artist named it Cloud Gate. Chicago named it the Bean. Chicago won.",
     ["A giant mirror shaped like a bean. You went to see it. It showed you yourself, upside down, in front of two hundred strangers.",
      "It is a sculpture of a bean. You are in it. So is everyone else. No one has ever looked good."],
     "Advance as normal; before you pay any rent, roll a die for yourself and a die for the player on your left, your reflection. "
     "If the two match, the Bean charms you and no rent is due. If they are within 1 of each other, you pay half rent. "
     "If they are 2 or more apart, you pay rent as normal and whoever rolled lower pays whoever rolled higher $10 for each point between them." + BUY,
     "duel", "new 2026-12-05, caption open: Dad 1:39 PM did not know what the Bean was; dice are his (match free, within 1 half rent, 2 or more the lower pays); the $10 a point is Aria's guess"),
]


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    by = {c["title"] for c in ours}
    clash = [c[0] for c in CARDS if c[0] in by]
    if clash:
        raise SystemExit(f"already exist {clash}")
    shutil.copy(path, BACKUP)
    for title, caption, alt, others, rule, kind, status in CARDS:
        ours.append({
            "title": title, "caption": caption, "alt_caption": alt, "other_tries": others, "rule": rule, "deck": "unassigned",
            "kind": "place_card", "roll_type": kind, "status": status, "source": "Dad 2026-12-05 1:19 PM",
            "aether": "Fifth five of the places without a card. Open: tune each roll against the property's rent; facts about each real place are unchecked.",
        })
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"added {len(CARDS)} place cards")


if __name__ == "__main__":
    main()
