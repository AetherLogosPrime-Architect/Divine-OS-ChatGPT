"""Applies the held and hidden sort and Dad's card fixes of 2026-12-03 7:56 PM (Aria). Run once; keeps a backup and refuses to run twice.

Dad approved the 13 hidden attacks and the 15 held tools (after seeing all 28 in full). In this step: kinds set to hidden or held, with
"Held." or "Held and hidden." at the front of each rule; Time Out rewritten (the lowest roller loses two turns, the second lowest one);
Demolition Derby (you pay half its cost, not collect it); The Pawn Shop (stays mortgaged at least three rounds); Casual Friday (the
rulebook says a salary is paid each time an Employee is used, not on a schedule); Underdog Day (a buff for the poorest player's next
card draw). Bait and Switch is NOT changed: Dad says it looks lopsided; options are offered in the conversation. Underdog Day leaves the
held group because it is now a buff given on the spot.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_held_hidden_sort_2026-12-03.json"

HIDDEN = ["Poison Pen Letter", "The Frame-Up", "Sabotage the Hotel", "Termites", "Demolition Derby", "Eviction Notice", "Margin Call",
          "Rug Pull", "Tipped Off the Cops", "Joyride", "Smear Campaign", "Poaching Season", "Bait and Switch"]
HELD = ["Leap Day", "Space Tourist", "Time Out", "Truth Serum", "Visiting Hours", "The Shortcut", "Wrong Platform", "Mystery Box",
        "The Pawn Shop", "Housing Market Crash", "Casual Friday", "Rent Strike", "An Offer You Cannot Refuse", "Estate Sale"]
RULES = {
    "Time Out": "Every player rolls a die. The lowest roller sits in the corner and loses their next two turns; the second-lowest loses their next turn. Ties reroll among the tied. It can catch anyone, including you.",
    "Demolition Derby": "Remove a rival's Public Works building; you pay half its cost.",
    "The Pawn Shop": "Mortgage one of your properties and collect DOUBLE the normal mortgage value. The shop keeps it: it stays mortgaged for at least three rounds, and only then can you unmortgage it, for the normal amount.",
    "Casual Friday": "For one round, every Employee works for free: using one costs no salary.",
    "Leap Day": "At any time on your turn, play it to take an extra turn right after this one.",
}
CAPTION_FIX = {}
AETHER = {
    "Time Out": "Dad 7:56 PM: his pick, option A, with two victims (lowest loses two turns, second lowest one). Can punish the user. Open: how ties are read at five or six seats.",
    "Demolition Derby": "Dad 7:56 PM: you pay half its cost, to the Bank (Aria's reading), not collect it.",
    "The Pawn Shop": "Dad 7:56 PM: the old version was free money (mortgage then unmortgage at once). Now it stays mortgaged at least three rounds; it earns no rent while mortgaged.",
    "Casual Friday": "Rulebook: a salary is paid to the Bank each time an Employee is USED, with no limit on uses; an Employee with no salary is always in use. So the card makes every use free for one round.",
    "Underdog Day": "Dad 7:56 PM: now a buff decided by current money; it lasts until used. Open: ties for least cash.",
}
UNDERDOG = ("The player with the least cash right now gets a buff that lasts until they use it: the next time they draw a card, they draw "
            "an extra one and keep the one they like.")


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    by = {c["title"]: c for c in ours}
    missing = [t for t in HIDDEN + HELD + ["Underdog Day"] if t not in by]
    if missing:
        raise SystemExit(f"cards not found: {missing}")
    shutil.copy(path, BACKUP)
    for t in HIDDEN:
        by[t]["kind"] = "hidden"
    for t in HELD:
        by[t]["kind"] = "held"
    for t, rule in RULES.items():
        by[t]["rule"] = rule
    by["Underdog Day"]["rule"] = UNDERDOG
    for t in HIDDEN + HELD:
        rule = by[t]["rule"]
        prefix = "Held and hidden. " if t in HIDDEN else "Held. "
        if not rule.startswith(("Held", "Cursed. ")):
            by[t]["rule"] = prefix + rule
        elif rule.startswith("Cursed. "):
            by[t]["rule"] = prefix + rule[len("Cursed. "):]
    for t, note in AETHER.items():
        by[t]["aether"] = note
    for t in HIDDEN + HELD + ["Underdog Day"]:
        by[t]["status"] = "revised 2026-12-03"
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"set {len(HIDDEN)} hidden and {len(HELD)} held; rewrote {len(RULES) + 1} rules")


if __name__ == "__main__":
    main()
