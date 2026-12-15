"""The sixteen "Advance to the Stock Exchange" cards, four per deck, each with its own twist (Aria, 2026-12-03 2:28 PM).

Dad's ruling: *"yes we can do 4 advance to stock exchanges per deck each having its own theme related to the deck its in, so each
comes with its own spice.. so the 4 in shennanigans also do something wonky the 4 in shady business are cursed, the 4 in
community chest effect other players and the 4 in chance are 2 good 2 bad outcomes"*.
The titles, funny lines and twists are ARIA'S PROPOSALS for Dad to change. The base move is the official one: advance to the
Stock Exchange, collecting your income if you pass a Pay Corner; landing there lets you buy one share of any company at par.
Run once; keeps data/ours.before_stock_exchange_2026-12-03.json and refuses to run twice.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_stock_exchange_2026-12-03.json"
BASE = "Advance to the Stock Exchange; if you pass a Pay Corner, collect your income. "
AETHER = ("Aria's proposal, Dad's 2:28 PM ruling. Aether: does arriving by a card count as 'landing' for dividends and the share purchase? "
          "All amounts are placeholders.")
SOURCE = "Dad 2026-12-03 2:28 PM"

CARDS = [
    # Shenanigans: wonky
    ("Shenanigans", "Wrong Door, Right Pigeon", "You followed a pigeon through a door marked STAFF ONLY. It was the Stock Exchange. The pigeon has a portfolio.",
     "A die picks the company from the share list (a 6 means your choice); you may buy one share of it at half the par price."),
    ("Shenanigans", "The Trading Floor Tango", "Everyone on the floor started dancing. Shares changed hands. Nobody remembers who led.",
     "Swap one share with the player on your left, each handing over one share picked blind by the other. If either of you has no shares, there is no swap and you collect $50 from the Bank."),
    ("Shenanigans", "The Landing Party", "You told the pigeon. The pigeon told everyone.",
     "Every other player rolls a die; the lowest roller also advances to the Stock Exchange. Dividends pay out for each landing."),
    ("Shenanigans", "Upside-Down Ticker", "The ticker tape ran backwards. A man sold everything he owned and bought it all back.",
     "This time, instead of buying a share you may sell one of yours to the Bank for double its par price."),
    # Shady Business: cursed
    ("Shady Business", "A Very Public Broker's Fee", "The broker has a boat. You are paying for the boat.",
     "Then pay the Pool 10% of your cash, rounded to the nearest dollar."),
    ("Shady Business", "A Hot Tip from a Man Named Dave", "Dave said it was a sure thing. Dave has not been seen since.",
     "You must buy one share of a company a die picks (a 6 means the table picks), paying par plus $50. If you are short, sell or mortgage to pay."),
    ("Shady Business", "Dividends, Redirected", "The cheque went to a different address. The address is a bakery.",
     "The dividends this landing sets off are paid to the Pool instead of to the shareholders."),
    ("Shady Business", "Compliance Hold", "Your paperwork is in order. Your paperwork is in a very long line.",
     "You lose your next turn while the paperwork clears."),
    # Community Chest: good, and it reaches other players
    ("Community Chest", "Free Round of Shares", "The bell rang. The bartender at the Exchange said the first one is on the house.",
     "You may buy one share on arrival. Every other player may also buy one share of any company right now, wherever they are, at half price."),
    ("Community Chest", "A Gift of Shares", "Grandma's bridge club said it is the thought that counts. It is also three shares.",
     "You may give one share you own to any player of your choice; if you do, collect $100 from the Bank for being so nice."),
    ("Community Chest", "A Friend at the Exchange", "You waved. They waved back. Both of you were holding a share.",
     "Choose another player; they also advance to the Stock Exchange and may buy one share there. Dividends pay out for each landing."),
    ("Community Chest", "Dividend Day Picnic", "Everyone brought a dish. Nobody brought a calculator.",
     "Name one company: every shareholder in it, you included, collects that company's dividend now, on top of the normal payout."),
    # Chance: two good, two bad
    ("Chance", "Opening Bell Luck", "You rang the bell. The bell rang back.",
     "Collect $200 from the Bank, and you may buy one share. (Good.)"),
    ("Chance", "The Early Bird Gets the Share", "You got there at six in the morning. The only other person there was the janitor, who is also a shareholder.",
     "You may buy one share at half par. (Good.)"),
    ("Chance", "Fat Finger", "You meant to buy one. Your thumb had other plans.",
     "Roll a die: on an odd number you must buy two shares of the same company at par; on an even number you must sell one share to the Bank at half par (with no share to sell, nothing happens). (Bad.)"),
    ("Chance", "Wrong Window", "You queued for forty minutes. It was the window for parking permits.",
     "You lose your next turn, and the dividends from this landing go unpaid. (Bad.)"),
]


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    titles = {c["title"] for c in ours}
    clash = [t for _d, t, _c, _r in CARDS if t in titles]
    if clash:
        raise SystemExit(f"titles already exist: {clash}")
    shutil.copy(path, BACKUP)
    for deck, title, caption, rule in CARDS:
        ours.append({"title": title, "caption": caption, "rule": BASE + rule, "deck": deck, "kind": "play_now",
                     "aether": AETHER, "status": "revised 2026-12-03", "source": SOURCE})
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"added {len(CARDS)} Stock Exchange cards")


if __name__ == "__main__":
    main()
