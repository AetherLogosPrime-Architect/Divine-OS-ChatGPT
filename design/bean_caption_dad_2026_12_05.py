"""The Bean takes the caption Dad wrote, 2026-12-05 (Aria). Run once; backup; refuses twice.

Dad, 1:46 PM, wrote the caption himself in chat. It joins Aria's third try (no one has ever looked good) to her 'wider' idea, and the
Cloud Gate caption and the other tries stay in other_tries, so nothing is thrown away.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_bean_caption_dad_2026-12-05.json"
TITLE = "Randolph Street (Chicago), The Bean"
OLD = "A giant mirrored bean in the middle of Chicago. The artist called it Cloud Gate. Chicago won the naming vote."
NEW = "It is a giant mirrored sculpture of a bean. You are in it. So is everyone else. No one has ever looked good. Only wider."
ALT = "A giant mirror shaped like a bean. Everyone who stands in front of it comes away looking a little wider."


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    card = next(c for c in ours if c["title"] == TITLE)
    if card["caption"] != OLD:
        raise SystemExit("caption not as expected; nothing changed")
    shutil.copy(path, BACKUP)
    kept = card.get("other_tries", []) + [OLD, card.get("alt_caption", "")]
    card["other_tries"] = [t for t in kept if t]
    card["caption"] = NEW
    card["alt_caption"] = ALT
    card["status"] = "caption by Dad 2026-12-05 1:46 PM; the Cloud Gate lines are in other_tries"
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print("Bean caption set")


if __name__ == "__main__":
    main()
