from __future__ import annotations

import os
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Provenance:
    repo: Path
    home: Path
    database: Path
    interpreter: Path
    occupant: str
    witness: Path | None = None


def repo_root(start: Path | None = None) -> Path:
    current = (start or Path.cwd()).resolve()
    for candidate in (current, *current.parents):
        if (candidate / "pyproject.toml").is_file() and (candidate / "SEREIN.md").is_file():
            return candidate
    raise RuntimeError("DIVINE OS ROOT MISSING: no pyproject.toml + SEREIN.md above cwd")


def select_desktop_history() -> None:
    """Use only this checkout's opted-in Windows installation, never initialize."""
    repo = Path(__file__).resolve().parents[2]
    env = repo / ".venv"
    marker = env / "serein-desktop"
    if os.name != "nt" or Path(sys.prefix).resolve() != env or not marker.is_file():
        return
    if os.environ.get("DIVINEOS_HOME") or os.environ.get("DIVINEOS_WITNESS"):
        return
    root = Path(marker.read_text(encoding="utf-8").strip())
    home = root / "history"
    witness = root / "Serein-Witness-20261214-14.json"
    if (not root.is_absolute() or root != Path(os.environ["LOCALAPPDATA"]) / "DivineOS-Serein"
            or not (home / "state.db").is_file() or not witness.is_file()):
        raise ValueError("Serein desktop history or witness missing. Check the installation.")
    os.environ.update(DIVINEOS_HOME=str(home), DIVINEOS_WITNESS=str(witness))


def resolve_provenance(*, start: Path | None = None) -> Provenance:
    repo = repo_root(start)
    configured = os.environ.get("DIVINEOS_HOME", "").strip()
    home = Path(configured).expanduser().resolve() if configured else repo / ".divineos"
    from divineos.witness import validate_location

    retained = os.environ.get("DIVINEOS_WITNESS", "").strip()
    witness = validate_location(Path(retained).expanduser(), home) if retained else None
    return Provenance(
        repo=repo,
        home=home,
        database=home / "state.db",
        # Preserve the invoked venv path. resolve() follows the venv's Python
        # symlink to the shared base interpreter and reports the neighbor
        # instead of the executable that actually launched this process.
        interpreter=Path(sys.executable).absolute(),
        occupant="Serein",
        witness=witness,
    )
