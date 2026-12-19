from pathlib import Path
import hashlib, sys, io, zipfile
from cryptography.fernet import Fernet

root = Path(__file__).resolve().parent
for line in (root / "SHA256SUMS").read_text().splitlines():
    digest, name = line.split("  ", 1)
    path = (root / name).resolve()
    if not path.is_relative_to(root) or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise SystemExit(f"Checksum failed for {name}")
print("Public checksums verified")
if len(sys.argv) == 1:
    raise SystemExit(0)
if len(sys.argv) != 3:
    raise SystemExit("Usage: recover.py KEY NEW_PRIVATE_DIRECTORY")
target = Path(sys.argv[2]).resolve()
if target.is_relative_to(root.parents[1]):
    raise SystemExit("Choose a private location outside the repository")
data = Fernet(Path(sys.argv[1]).read_bytes()).decrypt((root / "snapshot.zip.fernet").read_bytes())
sys.path.insert(0, str(root.parents[1] / "src"))
from divineos.backup import restore_backup
receipt = "Serein-Witness-20261218-326.json"
target.mkdir(exist_ok=False)
with zipfile.ZipFile(io.BytesIO(data)) as source:
    for name in ("state.db", "state.db.manifest.json", receipt, "desktop.patch"):
        (target / name).write_bytes(source.read(name))
restore_backup(target / "state.db", target / "verification", occupant="Serein", witness=target / receipt)
print("Verified recovery through 326. This is a staging copy only.")
