"""Restore the December 18 house into a new verification directory."""
import io
import sys
import zipfile
from pathlib import Path

from cryptography.fernet import Fernet

root = Path(__file__).resolve().parent
repo = root.parents[1]
sys.path.insert(0, str(repo / "src"))
from divineos.backup import restore_backup
from divineos.house import visit
from divineos.paths import Provenance
from divineos.runtime import Runtime

if len(sys.argv) != 3:
    raise SystemExit("Usage: recover.py KEY NEW_PRIVATE_DIRECTORY")
target = Path(sys.argv[2]).resolve()
if target.is_relative_to(repo):
    raise SystemExit("Use a private folder outside the repository")
cipher = Fernet(Path(sys.argv[1]).read_bytes())
data = cipher.decrypt((root / "house.fernet").read_bytes())
target.mkdir(exist_ok=False)
with zipfile.ZipFile(io.BytesIO(data)) as z:
    for name in ("state.db", "state.db.manifest.json", "witness.json",
                 "sources/mansion/first-expedition.jpg", "sources/mansion/petri.jpg"):
        file = target / name
        file.parent.mkdir(exist_ok=True, parents=True)
        file.write_bytes(z.read(name))
receipt = target / "witness.json"
home = target / "verification"
db = restore_backup(target / "state.db", home, occupant="Serein", witness=receipt)
runtime = Runtime(Provenance(repo, home, db, Path(sys.executable), "Serein", receipt))
brief, health = runtime.briefing_result(require_handoff=True)
if not health.healthy or health.event_count != 799 or "0901a05ff56444ab980669170d9ba13f" not in brief:
    raise SystemExit("Unexpected restored history")
for room, phrase in (("anchor", "charcoal"), ("garden", "carriage"),
                     ("observatory", "study.observe")):
    if phrase not in visit(runtime, room):
        raise SystemExit(f"Missing {room} evidence")
print("Verified 798 events plus the restore, handoff, rooms and study. Staging only.")
