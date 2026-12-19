from datetime import UTC, datetime, timedelta
import json

import pytest

from divineos.automatic import checkpoint, enable
from divineos.backup import restore_backup
from divineos.delivery import deliver
from divineos.house import study, visit
from divineos.runtime import Runtime


@pytest.fixture
def house(provenance):
    r = Runtime(provenance)
    r.initialize()
    r.remember("Welcome", "fixture")
    r.record_handoff(dict(completed=[], decisions=[], blocked=[], unfinished=[], next_step="Visit"))
    return r


def test_room_recall_and_quiet(house):
    for text in ("An island and a cup", "Our octopus knows embodiment", "Clean carriage and Petri"):
        house.remember(text, "room/" + ("garden" if "Petri" in text else "anchor") + " | note")
    for i in range(6):
        house.remember(str(i), "other")
    req = dict(session_id="other", hook_event_name="SessionStart")
    deliver(house, req)
    for prompt, expected in (("cup?", "island"), ("Embodiment", "octopus"),
                             ("clean carriage", "Petri")):
        req.update(hook_event_name="UserPromptSubmit", prompt=prompt)
        assert expected in deliver(house, req)
        assert deliver(house, req) is None
    assert "island" not in visit(house, "garden")
    assert "Petri" in visit(house, "garden")


def test_predictions_and_order(house):
    args = ("rain", "claim", "receipt", "model", "window")
    with pytest.raises(ValueError):
        study(house, "observe", *args)
    study(house, "predict", *args)
    with pytest.raises(ValueError):
        study(house, "predict", *args)
    study(house, "observe", *args)
    assert visit(house, "observatory").index("predict") < visit(house, "observatory").index("observe")


def test_private_restore(house, tmp_path):
    now = datetime(2026,12,18,tzinfo=UTC)
    assert checkpoint(house, now) is None
    for bad in (house.provenance.repo, house.provenance.home):
        with pytest.raises(ValueError):
            enable(house, bad)
    enable(house, tmp_path / "shelf")
    first = checkpoint(house, now)
    assert checkpoint(house, now) is None
    assert json.loads((first / "witness.json").read_text())["seq"] == 3
    restore_backup(first/"state.db", tmp_path/"test", occupant="Serein", witness=first/"witness.json")
    second = checkpoint(house, now+timedelta(hours=6))
    assert first != second and first.is_dir()
    (second/"witness.json").unlink()
    with pytest.raises(RuntimeError):
        checkpoint(house, now+timedelta(hours=6))
