"""Third pass on the Shenanigans deck, 2026-12-03 (Aria): Dad's rulings of 1:35 PM, plus clean instructions for every
changed card. Dad's words had been pasted into some rules; each rule here is written as plain steps a player can follow,
and anything for Aether to balance or confirm moves into a separate "aether" field so it stops cluttering the rule.

Run once; keeps data/ours.before_clean_2026-12-03.json and refuses to run twice.
"""

import json
import shutil
from pathlib import Path

HERE = Path(__file__).parent
DATA = HERE / "data"
BACKUP = DATA / "ours.before_clean_2026-12-03.json"
STAMP = "revised 2026-12-03"

# title -> (clean rule, note for Aether or "")
CLEAN = {
    "Bridge Troll": ("Employee card. While you hold him, every player who crosses London Bridge pays you $100.",
        "Does he draw a salary like other Employees? What is the right toll?"),
    "The Escape Artist": ("Held. When you would be sent to Jail, roll a die: on 4, 5 or 6 you stay where you are and your turn ends. If you are already in Jail, the same roll (4, 5 or 6) sets you free.",
        ""),
    "Time Traveler": ("For the next few turns you move backward instead of forward.",
        "How many turns? Replaces the old rewind, which was too hard to build."),
    "Street Dice": ("Every player must put $100 in the middle. If you are short, you sell or mortgage property to pay; if you still cannot pay, you are bankrupt. Everyone rolls and the highest roll takes the pot. A tie rerolls among the tied players only.",
        "Bankruptcy is not built in the referee yet. Who inherits a bankrupt player's property when the cause is a pot?"),
    "Court Jester": ("Choose a player. On their next roll, an even total moves them forward and an odd total moves them backward.",
        "Which dice count? Suggestion: the two main dice, not the speed die."),
    "March Madness": ("Every player puts all their Employee cards in one pool. Everyone rolls to set the draft order, then each player takes one card from the pool in turn until the pool is empty. A player who put in none still drafts.",
        "If there are fewer Employee cards than players, the last pickers get none. Special Employees (Intern, Bridge Troll) keep their own rules when dealt out again."),
    "Prison Break Talent Show": ("Every player in Jail is released and you go to Jail in their place. If nobody is in Jail, you collect $100 for ticket sales.",
        "Now a Chance card."),
    "Billionaire Buyout": ("The Billionaire moves to the next unowned property and buys it. Its rent goes to the Pool. Any player may take it from him by paying the rent owed and then the property's price.",
        "Reading of Dad's note: you pay the rent first, then the price, to own it."),
    "The Merger": ("Every player puts all their cash together. It is split evenly among everyone, and any leftover dollars go to the Pool.",
        "Now affects the whole table."),
    "The Understudy": ("Choose the player with the least cash. You and that player merge: add your cash together and split it evenly, with any leftover dollar going to the Pool.",
        "Now a Chance card."),
    "Space Tourist": ("Move directly to any square you choose. You lose your next turn while you come down.",
        "The lost turn is the whole price (the $200 fee is gone)."),
    "The Intern": ("Draw an Employee card. As long as you hold that Employee he draws no salary. This lasts until he is lost, taken, or returned to the pile.", ""),
    "Passport Control": ("Move to the nearest Airport and collect any bonuses you pass along the way.", ""),
    "The Goldfish Audit": ("Roll a die. On the winning numbers, every other player pays $100 to the Pool.",
        "OPEN: Dad wrote 1-2 and 4-6; which numbers win, and what happens on a 3?"),
    "The Backflip": ("Choose one: pay the Bank $500, or pay $200 and lose your next turn.",
        "Now a Chance card."),
    "The Great Blackout": ("Pay the Pool $100 for each Utility you own. Every player who owns no Utility collects $50 from the Bank for candles.",
        "Now a Chance card."),
    "Bailout Piñata": ("Roll a die. On 1-2 you collect the whole piñata. On 4-6 it is split among all the players, you included.",
        "OPEN: what happens on a 3, and how big is the piñata?"),
    "The Stock Tip": ("Collect $300 and take a Travel Voucher.", "Now a Chance card."),
    "The Red-Eye": ("Advance directly to Cass Avenue and resolve it; collect $50 from the Bank for the goat. Jet lag: on your next turn, subtract 3 from your roll (a 12 becomes 9, and never below zero).", ""),
    "The Investment Police": ("Advance to Investment Tax, collecting any bonuses on the way. When you arrive, choose: pay double the Investment Tax, or go to Jail.", ""),
    "Between Eight and Five": ("Advance to the Cable Company. Roll a die: on 1-3 the installer arrives on time and you collect $200 for the free upgrade; on 4-6 he never comes and you lose your next turn waiting by the window.",
        "Aria's proposal for the story; Dad changes it. Aether balances the $200."),
    "The Squeeze": ("Advance, collecting any bonuses on the way. Then roll once for your winnings: on 1-4 you keep them; on 5 they are split among all the players; on 6 they go to the Pool.",
        "Does 'all the players' include you? A funnier title is still to come."),
    "A Very Bad Chip Shot": ("Pay the normal cost for the square. Then roll a die: on a 1, pick a random player who holds a car; they roll a die and on 1-3 their car is wrecked. If nobody holds a car, one building drops a level, like a broken window.",
        "The 1-3 hit chance is Aria's placeholder."),
    "Estate Sale": ("Auction 3 or 5 unowned properties one after another; everyone may bid on each. You collect 10% of the winning bids.",
        "If fewer properties are unowned, auction what exists. Which of 3 or 5?"),
    "The Boss Smiled": ("Collect a double payday, then take one Employee card or one Public Works card.", "Amounts for Aether to balance."),
    "Hazard Pay": ("Held, one use. When you land on a hazard square (a tax or any square that hurts you and cannot be owned), play this to cancel it and collect $300.", "Amount for Aether to balance."),
    "Banking Crash": ("Global event. While it is active, no player may cash out more than 25% of an investment at a time, rounded to the nearest dollar.",
        "OPEN: how long does it stay active?"),
    "Double or Nothing": ("The player who plays it flips a coin on the next rent they pay: heads, they pay double; tails, they pay nothing.", ""),
    "Mystery Box": ("Open it where you stand and roll a die: 1-2 take a Public Works card; 3-4 take an Employee card; 5-6 take a Stock of your choice.",
        "If a pile is empty, take the next one up? Aether confirms."),
    # Dad's rulings of 1:35 PM
    "The Great Reshuffle": ("Shuffle every discard pile back into its deck. Then every player draws one free card from any of these four decks: Shenanigans, Chance, Community Chest or Shady Business.",
        "Dad: the other decks are too powerful to hand out free."),
    "The Settlement Check": ("Every other player collects $100 from the Bank, then gives $75 of it to you, the lawyer. Each of them keeps $25 and takes a Travel Voucher.",
        "Reading: the lawyer collects only the $75s, no $100 of their own."),
    "Truth Serum": ("Every held card in anyone's hand is turned face up until it is played. Any hidden cards picked up after this stay hidden.", ""),
    "The Lucky Penny": ("Held, one use. At any time, make any one player reroll one die, or reroll one of your own, then the penny is spent.",
        "Check: reroll your own die only, or anyone's?"),
    "Mutiny": ("Every player passes their cheapest property to the player on their left. A player with no property pays $100 to the player on their left instead.",
        "Dad said 'pay $100 or something'; to the player on the left is my reading."),
    "The Whistleblower": ("The player with the biggest Pyramid Scheme loses half of it: a quarter goes to the Pool and a quarter goes to you, the whistleblower. If nobody has one, every player adds $100 to their investment.",
        "Dad said 'investment'; I read it as the Pyramid Scheme. The $100 fallback starts an investment for those who have none."),
    "The Black Cat": ("A cat appears on your square and you pay $50. For one round it wanders. Each player it crosses rolls a die for a misfortune: 1 pay $100 to the Pool; 2 lose your next turn; 3 move back 3 spaces; 4 your next roll is halved; 5 give $50 to the player on your right; 6 the cat likes you, nothing happens.",
        "Aria's first list of misfortunes; Dad and Aether change it. Replaces the doubling $100/$200/$400."),
}
FORTUNE_CAT = {
    "title": "The Fortune Cat", "caption": "It is gold, it waves one paw, and it is weirdly smug about it.", "deck": "Shenanigans", "kind": "play_now",
    "rule": "A lucky cat appears on your square. For one round it wanders. Each player it crosses rolls a die for a fortune: 1 nothing, the cat ignores you; 2 collect $50; 3 move forward 3 spaces; 4 take a Travel Voucher; 5 collect $100; 6 roll again.",
    "aether": "Aria's first list of fortunes; the opposite of the Black Cat. Dad and Aether change it.",
    "status": STAMP, "source": "Dad 2026-12-03 1:35 PM"}
# official cards that move to another deck, and how many extra of ours that makes in that deck
MOVES = {"GET OUT OF JAIL FREE": "Chance", "GO TO JAIL": "Chance"}


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    by = {c["title"]: c for c in ours}
    missing = [t for t in CLEAN if t not in by]
    if missing:
        raise SystemExit(f"cards not found: {missing}")
    shutil.copy(path, BACKUP)
    for t, (rule, aether) in CLEAN.items():
        by[t]["rule"] = rule
        by[t]["aether"] = aether
        by[t]["status"] = STAMP
    by["The Squeeze"]["caption"] = "PROPOSED NEW TITLE: The Python Hugs Back. A python gave your winnings a hug and has opinions about the number five."
    ours.append(FORTUNE_CAT)
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"rewrote {len(CLEAN)} rules, added The Fortune Cat")


if __name__ == "__main__":
    main()
