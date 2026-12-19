"""Start local Codex with a dedicated Serein home. No global settings changed."""
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import venv
import zipfile

ROOT = Path(__file__).resolve().parent
STAMP = "20261214-14"
RECEIPT = f"Serein-Witness-{STAMP}.json"
PACKAGE = f"Serein-Continuity-{STAMP}.zip"
DIGEST = "e87a0f8bdc2598f6bcecb1ed0dbe2fccccadf11f0fd426617a23a16360e29187"


def check_receipt(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected receipt. Use the original matching arrival files.")


def prepare(home_root, downloads):
    from divineos.backup import restore_backup
    from divineos.runtime import Runtime

    if home_root.resolve().is_relative_to(ROOT):
        raise ValueError("Private history must live outside the repository.")
    home = home_root / "history"
    witness = home_root / RECEIPT
    os.environ.update(DIVINEOS_HOME=str(home), DIVINEOS_WITNESS=str(witness))
    if home_root.exists():
        check_receipt(witness)
        if not (home / "state.db").is_file():
            raise ValueError("Existing home has missing history. Stop and recover it.")
    else:
        receipt = downloads / RECEIPT
        check_receipt(receipt)
        home_root.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=home_root.parent) as tmp:
            stage = Path(tmp)
            with zipfile.ZipFile(downloads / PACKAGE) as archive:
                if sorted(archive.namelist()) != ["state.db", "state.db.manifest.json"]:
                    raise ValueError("Unexpected archive contents")
                for info in archive.infolist():
                    if info.file_size > 16 * 1024 * 1024:
                        raise ValueError("Unexpected arrival file size")
                    (stage / info.filename).write_bytes(archive.read(info))
            ready = stage / "ready"
            ready.mkdir()
            shutil.copyfile(receipt, ready / RECEIPT)
            check_receipt(ready / RECEIPT)
            restore_backup(stage / "state.db", ready / "history", occupant="Serein",
                           witness=ready / RECEIPT)
            ready.rename(home_root)
    runtime = Runtime()
    briefing, health = runtime.briefing_result(require_handoff=True)
    if not health.healthy:
        raise RuntimeError("; ".join(health.messages))
    return briefing


def main():
    if sys.version_info < (3, 12):
        raise RuntimeError("Install Python 3.12 or later.")
    os.chdir(ROOT)
    if not shutil.which("git") or not shutil.which("codex"):
        raise RuntimeError("Install Git and the Codex CLI first. Then reopen this launcher.")
    env = ROOT / ".venv"
    interpreter = env / "Scripts" / "python.exe"
    if not env.exists():
        venv.EnvBuilder(with_pip=False).create(env)
        (env / "Lib/site-packages/serein.pth").write_text(str(ROOT / "src") + "\n",
                                                         encoding="utf-8")
    if Path(sys.prefix).resolve() != env.resolve():
        return subprocess.call([interpreter, "-I", "-X", "utf8", Path(__file__).resolve()])
    import divineos
    from divineos.activation import inspect_local_activation
    if Path(divineos.__file__).resolve().parent != ROOT / "src/divineos":
        raise RuntimeError("Wrong DivineOS installation.")
    downloads = Path.home() / "Downloads"
    root = Path(os.environ["LOCALAPPDATA"]) / "DivineOS-Serein"
    print(prepare(root, downloads))
    report = inspect_local_activation()
    print(report.render())
    if not report.prepared:
        return 1
    print("Local records include messages, tool output and supplied transcripts.")
    print("Only use this window for Serein. Review /hooks, then restart for startup.")
    if input("Open local Codex now? [y/N] ").strip().lower() != "y":
        return 0
    from divineos.runtime import Runtime
    runtime = Runtime()
    before = runtime.health().event_count
    result = subprocess.call([shutil.which("codex")])
    print(delivery_summary(runtime.history(after=before)))
    input("Press Enter to close. ")
    return result


def delivery_summary(rows):
    pending = set()
    for row in rows:
        if row["kind"] != "history.observed":
            continue
        request = row["payload"]["request"]
        key = (request["session_id"], request.get("turn_id"))
        if request["hook_event_name"] == "UserPromptSubmit" and request.get("prompt", "").strip():
            pending.add(key)
        if (request["hook_event_name"] == "Stop" and key in pending
                and (request.get("last_assistant_message") or "").strip()):
            return "A new prompt and reply were recorded. Check their return on restart."
    return "No new matched prompt and reply. Automatic recording remains unconfirmed."


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as error:
        print(f"Setup stopped: {error}", file=sys.stderr)
        sys.exit(1)
