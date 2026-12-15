"""Plane Tickets, Greyhounds and Monorail Passes, 2026-12-04 (Aria). Run once; backup; refuses to run twice.

Dad, 4:14 PM: Plane (3 copies): A with "a baby who was not", C, and D as "You were told to arrive three hours early. You did, and the plane
arrived 3 hours late.." Greyhound (2 copies): A and C. Monorail (3 copies): A, B and C, with B fixed to "the view was a parking lot, next to
another parking lot". The Bridge Crossing and the Ferry Ticket wait for new alternatives. All held (the original vouchers are).
"""

import json
import shutil
from pathlib import Path

DATA = Path(__file__).parent / "data"
BACKUP = DATA / "ours.before_plane_greyhound_monorail_2026-12-04.json"
HELD = "Held: keep until needed (or expired); play on your turn instead of rolling: "
PLANE = HELD + "advance to any Airport. Do not pay rent."
GREY = HELD + "advance to any space on your current track."
MONO = HELD + "advance to any Monorail. Do not pay rent."
CARDS = [
    ("The Middle Seat", "You got the middle seat, between a man who was asleep and a baby who was not.", PLANE),
    ("The Luggage", "The flight was on time. The luggage was not. You have never been so happy about half of anything.", PLANE),
    ("Three Hours Early", "You were told to arrive three hours early. You did, and the plane arrived three hours late.", PLANE),
    ("The Towns You Never Knew Existed", "The bus stopped in every town you didn't know existed. One of them didn't know it existed either.", GREY),
    ("The Man Next to You", "The man next to you told you his whole life story. By the end you were somewhere new, and he had a nickname for you.", GREY),
    ("It Has Never Been Late", "It's a train on a single rail. It has never been late, and it has never been where you wanted.", MONO),
    ("The View", "You rode the monorail for the view. The view was a parking lot, next to another parking lot.", MONO),
    ("The Future, for Sixty Years", "A man in a suit said monorails are the future. He has been saying it for sixty years.", MONO),
]


def main():
    path = DATA / "ours.json"
    if BACKUP.exists():
        raise SystemExit("already applied (backup exists); not running twice")
    ours = json.loads(path.read_text(encoding="utf-8"))
    have = {c["title"] for c in ours}
    clash = [t for t, _c, _r in CARDS if t in have]
    if clash:
        raise SystemExit(f"already exist: {clash}")
    shutil.copy(path, BACKUP)
    for title, caption, rule in CARDS:
        ours.append({
            "title": title, "caption": caption, "rule": rule, "deck": "Travel Voucher", "kind": "held", "copies": 1,
            "status": "new 2026-12-04", "source": "Dad 2026-12-04 4:14 PM",
            "aether": "Official vouchers with Dad's counts: Plane Ticket x3, Greyhound x2 (trimmed from 3), Monorail Pass x3. Held; one card per caption.",
        })
    path.write_text(json.dumps(ours, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"added {len(CARDS)} cards")


if __name__ == "__main__":
    main()
