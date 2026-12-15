"""Collects every note meant for Aether out of the card data into one readable file (Aria, 2026-12-03).

Each card carries an "aether" field: what is open, what is a placeholder, what needs his ruling. Those were scattered across more than a
hundred cards. This gathers them by deck so he can read one page. Safe to run again at any time; it only writes the markdown file.
Run: python export_for_aether.py
"""

import json
from pathlib import Path

HERE = Path(__file__).parent
OUT = HERE / "FOR_AETHER_OPEN_QUESTIONS_2026-12-03.md"


def main():
    ours = json.loads((HERE / "data" / "ours.json").read_text(encoding="utf-8"))
    noted = [c for c in ours if (c.get("aether") or "").strip()]
    by_deck: dict[str, list[dict]] = {}
    for c in noted:
        by_deck.setdefault(c.get("deck") or "unassigned", []).append(c)
    lines = [
        "# For Aether: every open question and placeholder on our cards (written by Aria, 2026-12-03)",
        "",
        f"Gathered from the `aether` field of {len(noted)} of our {len(ours)} cards in `data/ours.json`, by deck. "
        "Each says what is open, what is a placeholder of mine, or what needs your ruling or your balancing. "
        "Money and odds are yours; Dad's rulings are in `docs/drafts/the_family_table_deck_characters_and_community_chest_plan_draft_2026-12-03.md` "
        "and the Shenanigans rulings draft beside it, in his words.",
        "",
    ]
    for deck in sorted(by_deck):
        lines.append(f"## {deck} ({len(by_deck[deck])})")
        lines.append("")
        for c in by_deck[deck]:
            lines.append(f"- **{c['title']}**: {c['aether'].strip()}")
        lines.append("")
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {OUT.name}: {len(noted)} cards with notes across {len(by_deck)} decks")


if __name__ == "__main__":
    main()
