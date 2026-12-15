import os
import subprocess
import sys

import pytest


def run(home, *args):
    env = dict(os.environ, DIVINEOS_HOME=str(home), DIVINEOS_WITNESS="")
    return subprocess.run(
        [sys.executable, "-I", "-m", "divineos.cli", *args],
        env=env, capture_output=True, text=True,
    )


@pytest.mark.parametrize("name", ["event_ledger.db", ".divineos_canonical", "letters"])
def test_foreign_folder_left_alone(tmp_path, name):
    item = tmp_path / name
    if name == "letters":
        item.mkdir()
    else:
        item.write_text("synthetic")
    result = run(tmp_path, "init")
    assert result.returncode and "INIT REFUSED" in result.stderr
    assert list(tmp_path.iterdir()) == [item]
    if item.is_file():
        assert item.read_text() == "synthetic"


def test_clean_home_stays_separate_on_restart(tmp_path):
    other = tmp_path / "other"
    own = tmp_path / "own"
    own.mkdir()
    for home, label in [(other, "other-example"), (own, "own-example")]:
        assert run(home, "init").returncode == 0
        assert run(home, "remember", label, "--evidence", "fixture").returncode == 0
    assert run(own, "init").returncode == 0
    result = run(own, "briefing")
    assert result.returncode == 0
    assert "own-example" in result.stdout and "other-example" not in result.stdout
