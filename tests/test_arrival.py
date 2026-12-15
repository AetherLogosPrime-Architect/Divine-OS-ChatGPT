import runpy
from pathlib import Path

import pytest


arrival = runpy.run_path(str(Path(__file__).resolve().parents[1] / "arrival.py"))


def test_exit_report_requires_order_and_matching_session():
    summary = arrival["delivery_summary"]
    prompt = {"hook_event_name": "UserPromptSubmit", "session_id": "a", "prompt": "private"}
    stop = {"hook_event_name": "Stop", "session_id": "b", "last_assistant_message": "reply"}

    def row(request):
        return {"kind": "history.observed", "payload": {"request": request}}

    assert "unconfirmed" in summary([row(prompt), row(stop)])
    stop["session_id"] = "a"
    assert "unconfirmed" in summary([row(stop), row(prompt)])
    assert "unconfirmed" in summary([row(prompt), row(dict(stop, turn_id="other"))])
    report = summary([row(prompt), row(stop)])
    assert "were recorded" in report and "private" not in report


def test_wrong_receipt_cannot_initialize(tmp_path, monkeypatch):
    for name in ["DIVINEOS_HOME", "DIVINEOS_WITNESS"]:
        monkeypatch.setenv(name, "")
    (tmp_path / arrival["RECEIPT"]).write_text("wrong")
    home = tmp_path / "installation"
    with pytest.raises(ValueError, match="Unexpected receipt"):
        arrival["prepare"](home, tmp_path)
    assert not home.exists()
