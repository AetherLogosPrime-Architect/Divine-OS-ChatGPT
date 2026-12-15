"""Second pass on the Shenanigans deck, 2026-12-03 afternoon (Aria): Dad's two rulings on untouched cards, funny captions,
a proposed Cable Company card, then rebuilds data/shenanigans_touched.json (replacing the one apply_rulings wrote).

Everything funny here is ARIA'S PROPOSAL for Dad to change; the plain rules are Dad's rulings or the official text.
Run once; keeps data/ours.before_spice_2026-12-03.json and refuses to run twice.
"""

import json
import shutil
from pathlib import Path

HERE = Path(__file__).parent
DATA = HERE / "data"
BACKUP = DATA / "ours.before_spice_2026-12-03.json"
STAMP = "revised 2026-12-03"
CABLE_OLD_TITLE = "Advance to the Cable Company (title and story to come)"

RULES = {
    "Double or Nothing": "The player who plays it flips a coin on the next rent THEY pay: heads, they pay double; tails, they pay nothing.",
    "Mystery Box": "Open it where you stand and roll: 1-2 a Public Works card, 3-4 an Employee card, 5-6 a Stock of your choice. (If a pile is empty, take the next one up; Aether confirms.)",
}
CAPTIONS = {
    "Court Jester": "Heads he's funny, tails you fall over. The crown is on backwards.",
    "Double or Nothing": "The coin has been wrong before. So have you.",
    "Mutiny": "Someone raised a flag. It is a tea towel.",
    "Mystery Box": "It rattles. It is warm. A note says DO NOT SHAKE. Everyone shakes it.",
    "Chaos Table": "Somebody flipped the table. Everyone's cards are still in the air.",
    "The Great Swap": "Everyone is in someone else's shoes. The shoes do not fit.",
    "The Squeeze": "PROPOSED NEW TITLE: The Python Hugs Back. A python gave your winnings a hug and has opinions about the number five.",
}
CABLE = {
    "title": "Between Eight and Five",
    "caption": "The cable installer promised to come between eight and five. He did not say which day.",
    "rule": "Advance to the Cable Company. Roll: 1-3 he shows up on time and you collect $200 for the free upgrade; 4-6 he never comes and you lose your next turn waiting by the window. (ARIA'S PROPOSAL for the story and the twist; Dad changes it; Aether balances the $200.)",
}

# Official Shenanigans cards Dad named, plus all twenty investment cards: title -> (new title, caption, plain rule note)
SPICE = {
    "Stock Market Soars": ("The Bulls Got Into the Espresso", "The bulls had a quad shot and ran straight through the china shop. Your investments are up 50%. The china is a learning experience.", "Rule unchanged: all pending investments up 50%."),
    "Stock Market Slumps": ("The Bears Got Into the Pie", "Someone left a pie on the windowsill. The bears have been in. Your investments are now half a pie, and the bear is asleep on the other half.", "Rule unchanged: all pending investments down 50%."),
    "Planning Permission": ("Planning Permission, in Triplicate", "You filled out the form in triplicate. They sent you a confirmation letter in triplicate and requested a confirmation letter of each confirmation letter, in triplicate.", "Rule unchanged: draw the top three cards of the Public Works deck, keep one, and shuffle the other two back in the deck."),
    "Investment Pays Dividends": ("The Check Came in the Mail", "It was addressed to you, and it was not a bill. You checked the envelope three times.", "Rule unchanged: collect 50% of the value of your investment from the Bank; the investment stays untouched. Held: keep until needed; play at any time; may be traded or sold. (Dad: rare because it is powerful; Aether may lower it to about 10% and add more cards of this kind.)"),
    "Electric Streetlights Installed on Every Block!": ("A Very Bright Idea", "Every block has a streetlight. Every streetlight has a bill. Every bill has a stockholder. Every stockholder now has a yacht.", "Rule unchanged: stockholders in National Utilities can immediately collect dividends; the owner of Electric Company who is also a stockholder collects triple."),
    "RENT DODGE!": ("Sorry, I'm Between Checks", "You told the landlord the check was in the mail. The mail has not been informed.", "Rule unchanged: play this card to avoid paying rent on another player's property. Held: keep until needed; play at any time; may be traded or sold."),
    "Retrial!": ("Your Lawyer Found a Loophole", "It was a very small loophole. Your lawyer was also a small houseplant. It charged you $100 for the oxygen.", "Rule unchanged: pay the Bank $100 and discard all of your pending Court Fees. Held: keep until needed; play at any time; may be traded or sold."),
    "Steam Power!": ("Late Faster", "The steam engine was invented so people could be late faster. The trains are late. The ships are late. The stockholders, somehow, are on time.", "Rule unchanged: stockholders in Allied Steamships and/or United Railways can immediately collect dividends; those who own at least one Railroad and one Harbor collect triple dividends."),
    "Award Winning Stunt Car": ("Eleven Takes", "The car flipped eleven times, carried the whole scene, and was not invited to the party.", "Rule unchanged: stockholders in American Motors and Motion Pictures can immediately collect dividends; stockholders in both collect double dividends."),
    "INTERRUPTION!": ("I'm Going to Stop You There", "A man said 'I'm going to stop you there' and then kept going, himself, for forty minutes.", "Rule unchanged: interrupt another player's turn; their turn ends immediately after resolving their current movement. Held: keep until needed; play at any time; may be traded or sold."),
    "Promotions": ("Congratulations on Your New Title", "It comes with no raise, a lanyard, and a very small trophy you also paid for.", "Rule unchanged: pay $100 to the Bank for every Employee you have."),
    "Cream of the Crop": ("Three Interviews", "You interviewed three people. All three said their greatest weakness was caring too much. You hired the one who blinked least.", "Rule unchanged: look at the top three cards of the Employee deck, pick one, and shuffle the other two back in the deck."),
    "Union Violation": ("The Break Room Has a Rulebook", "The union found out you made someone work through lunch. They have a form for this. It is a very long form.", "Rule unchanged: pay $150 for each Employee card you have; if you have the Union Representative, you pay nothing."),
    "Paperwork Switcheroo": ("Wrong Folder", "Your folder landed on the wrong desk. The clerk called it a clerical error. By the time anyone noticed, it was somebody else's building.", "Rule unchanged: swap an unbuilt Public Works card with an unbuilt Public Works card of another player; if you have none, draw one from the deck instead."),
    "Account Switcheroo!": ("The Whole Filing Cabinet", "Two cabinets, one night, and a janitor who was only trying to help.", "Rule unchanged: exchange all your unbuilt Public Works cards with a player of your choice; if you have none, draw two from the deck instead."),
    "Voiding Contracts": ("Null and Void, Politely", "The lawyer said 'null and void' very gently, the way a doctor says 'we should talk.'", "Rule unchanged: a player of your choice must return an unbuilt Public Works card of your choosing to the deck."),
    "Death AND Taxes!": ("The Two Things", "The only certain things in life. Somebody found a way to do both on the same day.", "Rule unchanged: pay 10% of your ready cash, or $10 for every property you own, to the Pool, then go directly to Jail. Also, you lose a turn."),
    "Criminal Lawsuit": ("A Short Trial", "The jury deliberated for a very long time. Then somebody found some dice.", "Rule unchanged: you and a player of your choice each roll two dice; the player with the lower total goes directly to Jail. (Moved to Shady Business, Dad.)"),
    "Hiring Spree!": ("We're Growing", "Everyone got a lanyard. Nobody got a desk.", "Rule unchanged: draw 2 Employee cards."),
    "Budget Cuts": ("The Memo", "The email said 'difficult decisions.' It had a thumbs-up emoji at the bottom.", "Rule unchanged: each player must return an Employee card to the deck, if they have any. (Moved to Community Chest, Dad: it affects every player.)"),
    "Downsize!": ("Right-Sized", "The memo called it right-sizing. It was just numbers. The numbers had his name on them.", "Rule unchanged: return an Employee card to the deck."),
    "Bank Error": ("The Bank Teller Sneezed", "Gary said 'bless me' and pressed Enter. The bank has asked everyone to be understanding. Nobody was.", "Dad's rule: roll; odd, add $100; even, take $100."),
    "Courtroom Turnabout": ("Objection! (It Was Him)", "You said 'it was him' so confidently that he said 'it was me?' The judge wrote it down before he could take it back.", "Rule unchanged: when you would go to Jail, another player of your choice goes instead; your turn ends."),
    "Relocate to Tax Haven": ("Gone Fishin' (Offshore)", "Your money took a holiday to an island with no phones and excellent lawyers.", "Rule unchanged: avoid paying on any tax space."),
    "GET OUT OF JAIL FREE": ("A Note from the Governor (Probably Real)", "It has a stamp. The stamp is crayon.", "Rule unchanged: keep until needed. Moves to the Chance pile."),
    "GO TO JAIL": ("A Wrong Turn at the Wrong Time", "Officer, this is a misunderstanding. The officer has heard that one.", "Rule unchanged: go directly to Jail, no Salary. Moves to the Chance pile."),
    "Risky Investment Pays Off": ("The Gamble Paid, Somehow", "You put it all on a horse named \"And you\". And you won.", "Rule unchanged: double your pending investment."),
    "Risky Investment Fails": ("Probably Did Not Win", "You bet it all on a horse named \"Probably\". They had a clear lead until the butterfly. The horse \"Probably\" has no regrets. You have several.", "Rule unchanged: your pending investment drops 75%."),
    "Investment Theft!": ("A Light-Fingered Banker", "A banker with a magician's hands tipped his hat. Every account is a little lighter. Yours is a little heavier. Funny how that works.", "Rule unchanged: steal $50 from each other pending investment."),
    "Investment Turns a Profit": ("Slow, Steady and Smug", "Up 20%. You have mentioned it at dinner, at the bank, and to a man at the gas pump, every single day, three times a day, since Tuesday.", "Rule unchanged: your pending investment up 20%."),
    "Economic Boom!": ("Champagne Fountain at the Bank", "A champagne fountain went up in the bank lobby. Every account is up 250%, and the teller is wearing a top hat for the first time.", "Rule unchanged: all pending investments up 250%."),
    "Investment Revealed as Ponzi Scheme!": ("It Was a Pyramid. It Was Always a Pyramid.", "Your adviser said 'get in on the ground floor.' He did not mention it was a tomb.", "Rule unchanged: your pending investment becomes $0."),
    "Childhood Investment Matures": ("Grandma's Savings Bond", "A bond from Grandma matured today. It came with a card with a five-dollar bill in it, and yes, you spent it all in one place.", "Rule unchanged: collect $300, or add $150 to your investment."),
    "Market Surge": ("A Rising Tide, a Small Boat", "A rising tide lifts all boats, including the one you've been bailing out since March.", "Rule unchanged: all pending investments up 20%."),
    "Volatile Investment": ("Coin Flip with Extra Steps", "Heads, you double it. Tails, you halve it. The coin was borrowed from a man who said it was 'basically fair.'", "Rule unchanged: flip a coin; heads doubles your investment, tails halves it."),
    "Market Struggle": ("A Bad Week at the Market", "Down 10%. Nobody knows why. A man on the television said 'a correction,' and then said it again, slower.", "Rule unchanged: all pending investments down 10%."),
    "Invest in a Startup!": ("Pitch Night: Umbrellas for Fish", "A man in a vest said fish are 'an underserved market.' He had a point. He did not have a plan.", "Rule unchanged: roll two dice, the result moves your investment from wiped out to tripled."),
    "Huge Recession": ("The Great Whoopsie", "Everything is zero. The bank held an emergency meeting, and the official word was 'whoopsie,' and there was something about a man named Gary.", "Rule unchanged: every investment becomes $0."),
    "Market Boom!": ("Everybody's Cousin Is a Day Trader", "Everything doubled. Your cousin says he saw it coming. He is legally blind.", "Rule unchanged: all investments doubled."),
    "Investment Opportunity": ("A Guy Knows a Guy", "A guy told me he knows a guy, that knows a guy, that knows a guy. Turns out I was that guy all along.", "Rule unchanged: advance to Investment; you may invest $200 more than usual."),
    "Accounting Error!": ("Gary Has Been Spoken To", "Every investor finds $100 they did not earn. Gary's badge says 'intern.' He has been here eleven years.", "Rule unchanged: every player with an investment adds $100."),
    "Bonds Mature": ("Boring Bonds, Gloriously Mature", "They matured. They did not mature in the exciting way. They matured the way cheese does, left out in the sun.", "Rule unchanged: add $100 to your investment, or set it to $100 if none."),
    "Overpriced Market": ("Eleven Dollars for a Tomato", "Eleven dollar tomatoes? What a deal! Last week they were $15.", "Rule unchanged: all investments down 15%."),
}
JUST_SAY_NO = [
    ("How about?.. no", "Polite. Firm. The question mark is doing a lot of work.", "Dad's title. Same effect as every Just Say NO."),
    ("Not today Satan", "The devil tried. The devil has been told.", "Dad's title. Same effect as every Just Say NO."),
]

OPINIONS = {
    "Plot Twist": "Keep. The random pick is the fun, and the $50 backup means it never fizzles.",
    "The Lucky Penny": "Keep. One tweak: make it one use only, so 'any time this round' cannot hang around.",
    "Election Day": "Keep. It is funniest at three players, where ties will come up often and the scandal will fire a lot. That is a feature.",
    "Costume Party": "Keep. If the left-hand player happens to own the property, nothing changes, which is a fine small fizzle.",
    "Gravity Fails": "Keep, but note three backward cards now (this one for everyone, Time Traveler for you, Court Jester for one target). Different enough; if the deck ever feels samey, swap this one.",
    "The Black Cat": "Keep. $100, then $200, then $400 is the biggest sting in the deck; Aether should check it cannot knock someone out in one lap.",
    "Bad Influence": "Keep. Short, mean and funny, and it works at any table size.",
    "Mutiny": "Keep, with a backup line: a player with no property just skips.",
    "Chaos Table": "Keep. If nobody holds a held card, it does nothing, which is its own joke.",
    "The Great Swap": "Keep. Swapping places across the two boards is the part Aether must check.",
    "The Chain Letter": "Keep. One of my favourites: a whole story told in dice.",
    "Block Party": "Keep, but it sends everyone to Community Chest, our dullest pile right now. It gets better as we spice that deck.",
    "Truth Serum": "Keep, but 'permanently' fights with 'cards picked up afterwards stay hidden'. I would say 'face up until played' so it is clear.",
    "The Great Reshuffle": "The weakest in the deck: housekeeping with no winner. Suggestion: after the shuffle, everyone draws one free card from the deck of their choice, the mop man's tip.",
    "Time Out": "Keep. Everyone else losing a turn is a big swing; Aether to check it is not too cruel with three players.",
    "The Whistleblower": "Keep, with a backup line: if nobody has a Pyramid Scheme, it does nothing and the newspaper moves on.",
    "The Bull and the Bear": "Keep. Plain and fair.",
    "The Settlement Check": "The dullest of the lot: money going in a circle, and the coupon in the caption does nothing. Suggestion: make the coupon real, a Travel Voucher for everyone except the lawyer.",
    "The Rubber Ducks": "Keep. The duck being a Travel Voucher is a good small joke.",
    "The Shoelace Assessor": "Keep. A pay-the-tax card, but the refund roll saves it.",
    "Treasure in the Trash": "Keep. Mystery Box now borrows its shape on purpose.",
    "Rung Too Hard": "Keep. Needs the investment dice from the engine.",
}


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    by = {c["title"]: c for c in ours}
    missing = [t for t in [*RULES, *CAPTIONS, CABLE_OLD_TITLE] if t not in by]
    if missing:
        raise SystemExit(f"cards not found: {missing}")
    shutil.copy(path, BACKUP)
    for t, rule in RULES.items():
        by[t]["rule"] = rule
        by[t]["status"] = STAMP
    for t, cap in CAPTIONS.items():
        by[t]["caption"] = cap
    by[CABLE_OLD_TITLE].update(CABLE)
    by[CABLE_OLD_TITLE]["status"] = STAMP + ", Aria's proposal"
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")

    rows = []
    for c in ours:
        text = (c.get("caption") or "") + "  " + (c.get("rule") or "")
        if str(c.get("status", "")).startswith("revised"):
            rows.append({"side": "ours", "title": c["title"], "deck": c.get("deck"), "touched": True, "note": text, "kind": ""})
        elif c.get("deck") == "Shenanigans":
            rows.append({"side": "ours", "title": c["title"], "deck": "Shenanigans", "touched": False, "note": text,
                         "kind": "Aria: " + OPINIONS.get(c["title"], "Keep.")})
    for o in json.loads((DATA / "official_shenanigans.json").read_text(encoding="utf-8")):
        t = o["title"]
        if t == "Just Say NO!":
            for nt, cap, note in JUST_SAY_NO:
                rows.append({"side": "official", "title": nt + "  (was Just Say NO!)", "deck": "Shenanigans", "touched": True, "note": cap + "  " + note, "kind": "held"})
        elif t in SPICE:
            nt, cap, note = SPICE[t]
            rows.append({"side": "official", "title": nt + "  (was " + t + ")", "deck": "Shenanigans", "touched": True, "note": cap + "  " + note, "kind": o.get("kind")})
        else:
            rows.append({"side": "official", "title": t, "deck": "Shenanigans", "touched": False, "note": o.get("text", ""),
                         "kind": "Dad: all good as is", "copies": o.get("copies", 1)})
    (DATA / "shenanigans_touched.json").write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
    touched = sum(1 for r in rows if r["touched"])
    print(f"touched rows {touched}, approved-as-is rows {len(rows) - touched}")


if __name__ == "__main__":
    main()
