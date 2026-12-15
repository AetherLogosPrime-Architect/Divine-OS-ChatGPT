"""Builds the card sheets from the JSON files in design/data (Aria, 2026-12-03, rewritten after the Shenanigans pass).

Sheet 1 (official.csv): the printed cards exactly as they are, for reference, never changed.
Sheet 2 (ours.csv): our custom cards as they stand now.
Sheet 3 (decks_now.csv): each deck of 100 slots as it would be today: ours in, official cards that make room out, official cards
we have reviewed shown with their new funny title and plain rule, official cards not yet looked at, and any open slots.

Which official cards make room is a PROPOSAL by a plain rule (plain money and plain move cards first; extra copies before first
copies), not a decision. Run: python build_sheets.py
"""

import csv
import json
from pathlib import Path

from apply_spice_2026_12_03 import JUST_SAY_NO, SPICE

HERE = Path(__file__).parent
DATA = HERE / "data"
DECKS = [
    ("Shenanigans", "official_shenanigans.json"),
    ("Chance", "official_chance.json"),
    ("Community Chest", "official_community_chest.json"),
    ("Shady Business", "official_shady_business.json"),
]
DROP_ORDER = ["plain_money", "advance_to_square", "other"]
DROP_PLAIN_OFFICIAL_CARDS = False  # off since Dad 2026-12-04 6:16 PM; trim by hand at the end
EXCHANGE_TITLE = "Advance to the Stock Exchange"
EXCHANGE_SOURCE = "Dad 2026-12-03 2:28 PM"
# Dad 2026-12-04, as he typed it: "shennanigans 49-71 need turned greed so i know which weve gone over and done (before balancing)".
# An official card is "gone over" once we have taken its funny version through with Dad. The four moved-in cards from the earlier
# session (two Jail cards, two Community Chest cards) were not gone over today, so they stay gold until they are.
GONE_OVER = (set(SPICE) - {"GET OUT OF JAIL FREE", "GO TO JAIL", "A Diverse Portfolio Pays Off!", "Holiday Season"}) | {"Just Say NO!"}
REVIEWED_DECKS = set()  # decks Dad has gone through card by card. Empty on 2026-12-04: Dad said he never went over #65 and #69, so "all good as is" had been a default I gave every untouched official card, not his ruling. A deck is added here only when he has actually read every card.
MOVES = {
    "GET OUT OF JAIL FREE": ("Shenanigans", "Chance"),
    "GO TO JAIL": ("Shenanigans", "Chance"),
    "A Diverse Portfolio Pays Off!": ("Shenanigans", "Community Chest"),
    "Holiday Season": ("Shenanigans", "Community Chest"),
    # Dad 2026-12-04: "them being in the shenannigans deck doesnt make them shennanigans they may belong in chance"
    "RENT DODGE!": ("Shenanigans", "Chance"),
    "Retrial!": ("Shenanigans", "Chance"),
    # Dad 2026-12-04 6:07 PM: the lawsuit goes to Shady Business; Budget Cuts affects every player, so Community Chest.
    "Criminal Lawsuit": ("Shenanigans", "Shady Business"),
    "Budget Cuts": ("Shenanigans", "Community Chest"),
}

# Clean plain rules for spiced official cards whose short note above is not a rule a player can follow.
PLAIN_RULE_OVERRIDES = {
    "Bank Error": "Roll a die. Odd: every pending investment goes up $100. Even: every pending investment goes down $100.",
    "GET OUT OF JAIL FREE": "Keep it until needed. Play it at any time to leave Jail free. It may be traded or sold.",
    "GO TO JAIL": "Go directly to Jail. Do not pass any Pay Corner and do not collect any Salary.",
    "Invest in a Startup!": "Roll two dice. 2-3: your investment becomes $0. 4-6: it is cut by half. 7-8: no effect. 9-10: it grows by half. 11: doubled. 12: tripled.",
    "Courtroom Turnabout": "Play it when you would be sent to Jail: a player of your choice goes in your place and your turn ends. You can only point at a player who is free (not in Jail); they may answer with a NO card, like any other card aimed at one player. Keep until needed; may be traded or sold.",
    "Relocate to Tax Haven": "Play it to avoid paying when you land on any tax space. Keep until needed; may be traded or sold.",
}


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def expand(records):
    """One row per physical card, so a card with 6 copies is 6 slots."""
    rows = []
    for r in records:
        for k in range(int(r.get("copies") or 1)):
            row = dict(r)
            row["copy"] = k + 1
            rows.append(row)
    return rows


def spiced_info(card):
    """(new title, funny line, plain rule) for an official card Dad has gone through, or None."""
    t = card["title"]
    if t == "Just Say NO!":
        nt, cap, _ = JUST_SAY_NO[(card["copy"] - 1) % len(JUST_SAY_NO)]
        return nt, cap, card.get("text", "")
    if t in SPICE:
        nt, cap, note = SPICE[t]
        plain = note.removeprefix("Rule unchanged: ")
        plain = plain[0].upper() + plain[1:]
        for old, new in (("investments up ", "investments go up by "), ("investment up ", "investment goes up by "),
                         ("investments down ", "investments go down by "), ("drops ", "drops by ")):
            plain = plain.replace(old, new)
        return nt, cap, PLAIN_RULE_OVERRIDES.get(t) or plain
    return None


def main():
    official = {deck: load(fn) for deck, fn in DECKS}
    ours = load("ours.json")

    with open(HERE / "official.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["deck", "n", "title", "text", "kind", "held", "copies"])
        for deck, recs in official.items():
            for r in recs:
                w.writerow([deck, r.get("n"), r.get("title"), r.get("text"), r.get("kind"), r.get("held"), r.get("copies", 1)])
    with open(HERE / "ours.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["deck", "title", "funny_line", "rule", "for_aether", "kind", "status", "source"])
        for r in ours:
            w.writerow([r.get("deck"), r.get("title"), r.get("caption"), r.get("rule"), r.get("aether", ""), r.get("kind"), r.get("status"), r.get("source")])

    decks_now, summary = [], []
    for deck, _ in DECKS:
        mine = [c for c in ours if c.get("deck") == deck]
        # Dad 2026-12-04 6:35 PM: "any and all advance cards from any deck aside from the travel deck can be moved to the travel
        # deck". The official ones leave every deck here; the travel deck keeps the famous places and the rest wait in the data files.
        slots = [s for s in expand(official[deck]) if MOVES.get(s["title"], (None, None))[0] != deck and s.get("kind") != "advance_to_square"]
        moved_in = []
        for src_deck, _fn in DECKS:
            for s in expand(official[src_deck]):
                if MOVES.get(s["title"], (None, None)) == (src_deck, deck):
                    moved_in.append(s)
        need = len(mine) + len(moved_in)
        dropped = []
        # Dad 2026-12-03: each deck gets four Stock Exchange cards of its own, so the official ones leave first, all of them.
        has_own_exchange = any(c.get("source") == EXCHANGE_SOURCE for c in mine)
        for s in slots:
            if has_own_exchange and s["title"] == EXCHANGE_TITLE:
                dropped.append(s)
        # Dad 2026-12-04 6:16 PM: "dont remove any yet keep them there even if its over 100 as we can trim afterwards". Only the
        # official Stock Exchange cards leave (his 12-03 ruling); the plain official cards stay and the deck shows over capacity.
        for kind in (DROP_ORDER if DROP_PLAIN_OFFICIAL_CARDS else []):
            pool = sorted((s for s in slots if s.get("kind") == kind and s not in dropped), key=lambda s: -s["copy"])
            for s in pool:
                if len(dropped) < need:
                    dropped.append(s)
        kept = [s for s in slots if s not in dropped]
        rows = [("OURS", c["title"], c.get("caption") or "", c.get("rule") or "", c.get("aether", ""), c.get("kind")) for c in mine]
        spiced_n = 0
        gone_n = 0
        for s in moved_in + kept:
            moved = s in moved_in
            info = spiced_info(s) if (moved or deck == "Shenanigans") else None
            if info:
                done = s["title"] in GONE_OVER
                if done:
                    gone_n += 1
                else:
                    spiced_n += 1
                state = ("OFFICIAL, gone over with Dad" if done else "OFFICIAL, funny version") + (", moved in" if moved else "")
                rows.append((state, f"{info[0]}  (was {s['title']})", info[1], info[2], "", s.get("kind")))
            elif moved:
                rows.append(("OFFICIAL, Dad: all good, moved in", s["title"], "", s.get("text", ""), "", s.get("kind")))
            elif deck in REVIEWED_DECKS:
                rows.append(("OFFICIAL, Dad: all good as is", s["title"], "", s.get("text", ""), "", s.get("kind")))
            else:
                rows.append(("OFFICIAL, not yet reviewed", s["title"], "", s.get("text", ""), "", s.get("kind")))
        open_slots = 100 - len(rows)
        rows += [("OPEN SLOT", "(room for one more card)", "", "", "", "")] * max(0, open_slots)
        for i, row in enumerate(rows, 1):
            decks_now.append([deck, i, *row])
        summary.append({
            "deck": deck, "official_originals": sum(int(x.get("copies") or 1) for x in official[deck]),
            "ours_in": len(mine), "official_moved_out": sum(1 for a, _b in MOVES.values() if a == deck),
            "official_moved_in": len(moved_in), "official_dropped": len(dropped), "deck_size_now": len(rows) - max(0, open_slots),
            "official_with_funny_version": spiced_n, "official_gone_over": gone_n, "official_reviewed_as_is": sum(1 for r in rows if r[0].startswith("OFFICIAL, Dad")),
            "official_not_yet_reviewed": sum(1 for r in rows if r[0] == "OFFICIAL, not yet reviewed"), "open_slots": max(0, open_slots),
            "over_capacity": max(0, -open_slots),
        })
    main_decks = {d for d, _ in DECKS}
    elsewhere = [c for c in ours if c.get("deck") not in main_decks]
    with open(HERE / "decks_now.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["deck", "slot", "state", "title", "funny_line", "rule", "for_aether", "kind"])
        w.writerows(decks_now)
    with open(HERE / "summary.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(summary[0]))
        w.writeheader()
        w.writerows(summary)
    (HERE / "sheets_data.json").write_text(json.dumps({
        "official": [{"deck": d, **r} for d, recs in official.items() for r in recs],
        "ours": ours, "decks": decks_now, "summary": summary,
        "elsewhere": [{"title": c["title"], "deck": c.get("deck")} for c in elsewhere],
    }, ensure_ascii=False), encoding="utf-8")
    for s in summary:
        print(s)
    # Dad 2026-12-04 6:49 PM: "none of them should be copies at all.. they should all have unique titles and captions". A card
    # printed in several copies stands in for cards we have not written, so name every one where the sheet is built.
    repeated = [(c.get("deck"), c["title"], int(c["copies"])) for c in ours if int(c.get("copies") or 1) > 1]
    for deck, title, n in sorted(repeated):
        print(f"REPEATED CARD: {deck} / {title} is printed {n} times; each copy still needs its own title and caption")
    print(f"{len(repeated)} of our cards are printed in more than one copy (Dad wants every card unique)")
    print("ours living outside the four main decks (Odd Jobs, Traps, Contraband, Employee, Global Events, place cards, unassigned):", len(elsewhere))


if __name__ == "__main__":
    main()
