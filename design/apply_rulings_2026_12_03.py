"""Applies Dad's Shenanigans rulings of 2026-12-03 (rounds one to three) to data/ours.json (Aria).

Source of truth for the wording: docs/drafts/the_family_table_shenanigans_rulings_25_proposals_draft_2026-12-03.md in Aria's
repository. Run once; it keeps a backup (data/ours.before_rulings_2026-12-03.json) and refuses to run twice.
Also writes data/shenanigans_touched.json: every Shenanigans card, ours and official, marked touched or untouched.
"""

import json
import shutil
from pathlib import Path

HERE = Path(__file__).parent
DATA = HERE / "data"
BACKUP = DATA / "ours.before_rulings_2026-12-03.json"
STAMP = "revised 2026-12-03"

# title -> fields to overwrite. A key starting with "+" appends to the existing text instead of replacing it.
CHANGES = {
    "Toll Troll": {"title": "Bridge Troll", "deck": "Employee", "kind": "employee",
        "rule": "Employee. For as long as you hold him, anyone who crosses London Bridge pays $100 to you. (Whether he draws a salary, and the amount: Aether balances.)"},
    "The Escape Artist": {"+rule": " If you are already in Jail, the same roll sets you free."},
    "Time Traveler": {"rule": "For a set number of your turns you move backward instead of forward. (How many turns: Aether balances; replaces the rewind, which was too hard to build.)"},
    "Karaoke Night": {"title": "Street Dice", "caption": "Everybody in. Nobody leaves with their pockets full.",
        "rule": "Everyone must put in $100; short of cash, you sell or mortgage a property, and if you still cannot pay you are bankrupt. Everyone rolls; the highest roll takes the whole pot; a tie rerolls among the tied."},
    "Court Jester": {"rule": "Choose a player. On their next roll, even moves them forward and odd moves them backward. (Which dice count: Aether decides; suggestion, the two main dice, not the speed die.)"},
    "The Billionaire Is Hungry": {"title": "March Madness", "caption": "Everybody's staff, one big pile, one big draft.",
        "rule": "Every Employee card from every player goes into one pool. Everyone rolls for order, then it runs like a draft pick until the pool is dealt out. A player with no Employees still drafts, so it also evens things out."},
    "Prison Break Talent Show": {"deck": "Chance"},
    "Billionaire Buyout": {"rule": "The Billionaire moves to the next unowned space and buys it; rent on it goes to the Pool. To take it from him, a player pays the rent owed and then the property's price."},
    "The Merger": {"rule": "Everyone at the table adds their cash together and it is split evenly (remainder to the Pool)."},
    "The Understudy": {"deck": "Chance", "rule": "Pick the player with the least cash; the two of you do a Merger: your cash is added together and split evenly (remainder to the Pool)."},
    "Space Tourist": {"rule": "Move directly to any square you choose; lose your next turn while you come down. That lost turn is the whole price."},
    "The Intern": {"rule": "Draw an Employee card. For as long as you hold that Employee he draws no salary, until he is lost, taken, or returned to the pile."},
    "Passport Control": {"rule": "Move to the nearest Airport and collect any bonuses along the way."},
    "The Goldfish Audit": {"rule": "Roll, weighted. On the winning numbers every other player pays $100 to the Pool (paying you back your own money was a fizzle). OPEN: Dad wrote 1-2 and 4-6; which outcome sits on which, and what a 3 does."},
    "The Backflip": {"deck": "Chance"},
    "The Great Blackout": {"deck": "Chance"},
    "Bailout Piñata": {"rule": "Roll, weighted. On 1-2 you collect the whole piñata. On 4-6 it splits among all the players, you included, like candy. OPEN: what a 3 does."},
    "The Stock Tip": {"deck": "Chance"},
    "The Red-Eye": {"+rule": " Jet lag: on your next turn your roll is 3 lower (a 12 becomes 9, and never below zero)."},
    "The Investment Police": {"rule": "Advance to Investment Tax, collecting every bonus on the way. Then choose: pay double the Investment Tax, or go to Jail."},
    "Open Mic Night": {"title": "Advance to the Cable Company (title and story to come)", "kind": "play_now",
        "caption": "OPEN: Dad wants a funny story and a twist here.",
        "rule": "Advance to the Cable Company. The funny story and the twist are still to be made. (Replaces Open Mic Night, cut because Street Dice covers it.)"},
    "The Squeeze": {"rule": "Advance, collecting every bonus on the way. Then roll once: 1-4 you keep your winnings; 5 you get squeezed and they are divided among all the players; 6 they go to the Pool. (A funnier title and voice are still to be made; whether you share in the 5 is for Aether.)"},
    "A Very Bad Chip Shot": {"rule": "Pay the normal cost, not extra. On a roll of 1, a random player who holds a car rolls; a hit wrecks the car. If nobody holds a car, a building drops one level, like a broken window. (What the target must roll to be hit is Aria's placeholder, 1-3 on a die; Aether balances.)"},
    "Estate Sale": {"rule": "3 or 5 unowned properties are auctioned one after another, everyone bidding on each. You, who drew it, collect 10% of the auction fees. (If fewer are unowned, auction what exists.)"},
    "The Boss Smiled": {"rule": "Double payday, plus one Employee card or Public Works card. (Amounts: Aether balances.)"},
    "Hazard Pay": {"kind": "held", "rule": "Held, single use. When you land on a hazard square (tax or any square that hurts and cannot be owned), it cancels the hurt and pays you $300. (Amount: Aether balances.)"},
}

NEW_CARDS = [
    {"title": "Banking Crash", "caption": "The vault is stuck, and the line is out the door.", "deck": "Global Events", "kind": "other",
     "rule": "Global event. While it is active, you may cash out only 25% of your investments at a time, rounded to the nearest dollar. How long it stays active is OPEN.",
     "status": STAMP + ", length open", "source": "Dad 2026-12-03 noon"},
]

# Official Shenanigans cards Dad named, by exact title. Investment-kind cards are added in main().
OFFICIAL_TOUCHED = {
    "Just Say NO!": "Two copies. Keep the effect; each copy gets its own title and voice: 'How about?.. no' and 'Not today Satan'.",
    "Stock Market Soars": "Spice only, effect fine.",
    "Stock Market Slumps": "Spice only, effect fine.",
    "Bank Error": "Odd or even roll: add or take $100.",
    "Courtroom Turnabout": "Needs spice.",
    "Relocate to Tax Haven": "Needs spice.",
    "GET OUT OF JAIL FREE": "Spice, and move to Chance.",
    "GO TO JAIL": "Spice, and move to Chance.",
}
INVESTMENT_NOTE = "Investment cards: adjust and spice (Dad item 24)."


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    by_title = {c["title"]: c for c in ours}
    missing = [t for t in CHANGES if t not in by_title]
    if missing:
        raise SystemExit(f"cards not found: {missing}")
    shutil.copy(path, BACKUP)
    for title, change in CHANGES.items():
        card = by_title[title]
        for k, v in change.items():
            if k.startswith("+"):
                card[k[1:]] = (card.get(k[1:]) or "") + v
            else:
                card[k] = v
        card["status"] = STAMP
    ours.extend(NEW_CARDS)
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")

    changed_titles = {CHANGES[t].get("title", t) for t in CHANGES} | {x["title"] for x in NEW_CARDS}
    rows = []
    for c in ours:
        if c["title"] in changed_titles:
            rows.append({"side": "ours", "title": c["title"], "deck": c.get("deck"), "touched": True, "note": c.get("rule", "")})
        elif c.get("deck") == "Shenanigans":
            rows.append({"side": "ours", "title": c["title"], "deck": "Shenanigans", "touched": False, "note": c.get("rule", "")})
    for o in json.loads((DATA / "official_shenanigans.json").read_text(encoding="utf-8")):
        t = o["title"]
        note = OFFICIAL_TOUCHED.get(t) or (INVESTMENT_NOTE if o.get("kind") == "investment" else None)
        rows.append({"side": "official", "title": t, "deck": "Shenanigans", "touched": note is not None,
                     "note": note or o.get("text", ""), "kind": o.get("kind"), "copies": o.get("copies", 1)})
    (DATA / "shenanigans_touched.json").write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
    touched = sum(1 for r in rows if r["touched"])
    print(f"ours changed: {len(CHANGES)}, new: {len(NEW_CARDS)}; touched rows {touched}, untouched rows {len(rows) - touched}")


if __name__ == "__main__":
    main()
