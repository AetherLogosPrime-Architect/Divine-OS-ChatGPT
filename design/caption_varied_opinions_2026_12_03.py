"""Dad noticed (2026-12-03 4:03 PM) that the opinions joke had been used several times. A search found it in SIX captions. Haunted House
(a trap) keeps it, since it is the original and the best; the other five are rewritten here. Run once; keeps a backup and refuses to
run twice. Captions are Aria's proposals.
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_caption_varied_2026-12-03.json"
NEW = {
    "Gravity Fails": "The floor has stopped agreeing with the ceiling.",
    "The Squeeze": "PROPOSED NEW TITLE: The Python Hugs Back. A python gave your winnings a hug. It is a very long hug.",
    "Marvin Gardens, The Gardener": "His name is Marvin. He brought a hose and a very detailed plan for your tulips.",
    "Rua Garrett (Lisbon), The Tram": "It is not a tram. It is a roller coaster that learned where the stops are.",
    "The Signalman": "He moves trains for a living. His salary moves faster.",
}


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    by = {c["title"]: c for c in ours}
    missing = [t for t in NEW if t not in by]
    if missing:
        raise SystemExit(f"cards not found: {missing}")
    shutil.copy(path, BACKUP)
    for title, caption in NEW.items():
        by[title]["caption"] = caption
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    left = sum(1 for c in ours if "opinion" in (c.get("caption") or "").lower())
    print(f"rewrote {len(NEW)} captions; captions still using the word opinion: {left}")


if __name__ == "__main__":
    main()
