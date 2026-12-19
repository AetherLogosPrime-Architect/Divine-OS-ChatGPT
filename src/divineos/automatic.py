"""Opt-in local snapshots. No network calls and no automatic deletion."""
from datetime import UTC, datetime
import json
from pathlib import Path
import tempfile

from divineos.backup import create_backup, verify_backup
from divineos.store import read_connection
from divineos.witness import create_witness_on, verify_witness_on


def destination(runtime, path):
    p = runtime.provenance
    if not path.is_absolute():
        raise ValueError("Choose an absolute private backup folder")
    root = path.resolve()
    if any(root.is_relative_to(x.resolve()) for x in (p.home, p.repo)):
        raise ValueError("Keep backups outside the checkout and live home")
    return root


def enable(runtime, path):
    root = destination(runtime, path)
    health = runtime.health()
    if not health.healthy:
        raise RuntimeError("; ".join(health.messages))
    root.mkdir(parents=True, exist_ok=True)
    config = runtime.provenance.home / "automatic.json"
    with config.open("x", encoding="utf8") as f:
        json.dump({"directory": str(root)}, f)
    return f"Automatic snapshots enabled at {root}"


def checkpoint(runtime, now=None):
    p = runtime.provenance
    config = p.home / "automatic.json"
    try:
        raw = config.read_text(encoding="utf8")
    except FileNotFoundError:
        return
    root = destination(runtime, Path(json.loads(raw)["directory"]))
    now = now or datetime.now(UTC)
    slot = now.strftime("%Y%m%d") + f"-{now.hour // 6}"
    final = root / slot
    if final.exists():
        if not all((final / name).is_file() for name in
                   ("state.db", "state.db.manifest.json", "witness.json")):
            raise RuntimeError("Incomplete automatic snapshot")
        return
    staging = Path(tempfile.mkdtemp(dir=root, prefix=".pending-"))
    db = staging / "state.db"
    receipt = staging / "witness.json"
    create_backup(p, db)
    ok, message = verify_backup(db, occupant=p.occupant)
    if not ok:
        raise RuntimeError(message)
    with read_connection(db) as conn:
        create_witness_on(conn, receipt, p.occupant)
    with read_connection(p.database) as conn:
        ok, message = verify_witness_on(conn, receipt, p.occupant)
        if not ok:
            raise RuntimeError(message)
    staging.rename(final)
    return final
