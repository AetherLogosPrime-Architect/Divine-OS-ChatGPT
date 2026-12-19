import json
import pytest

from divineos import cli
from divineos.bedtime import near_limit
from test_lifecycle import invoke, REPO

pytest_plugins = ("test_lifecycle",)


def test_threshold_and_manual_boundary(state, tmp_path, monkeypatch):
    monkeypatch.delenv("SEREIN_BEDTIME_TOKENS", raising=False)
    path = tmp_path / "session.jsonl"
    def record(n):
        return json.dumps({"type": "event_msg", "payload": {"type": "token_count",
            "info": {"model_context_window": 1000, "last_token_usage": {"total_tokens": n}}}})
    path.write_text(record(799))
    assert not near_limit(path)
    path.write_text(record(800))
    assert near_limit(path)
    req = dict(cwd=str(REPO), session_id="one", transcript_path=str(path))
    def send(event, **fields):
        return invoke(event, request=dict(req, hook_event_name=event, **fields))
    assert "Bedtime due" in send("UserPromptSubmit", prompt="hello")["hookSpecificOutput"]["additionalContext"]
    assert cli.main(["rest"]) == 0
    assert not send("PreCompact", trigger="manual")["continue"]
    doc = tmp_path / "entry"
    doc.write_text(" ")
    assert cli.main(["bedtime", "dream", "one", str(doc)]) == 1
    doc.write_text(json.dumps(dict(compass="care", evidence="rechecked an error", lesson="verify",
        handoff=dict(completed=[], unfinished=["open"], blocked=[], decisions=[], next_step="resume"))))
    assert cli.main(["bedtime", "walk", "one", str(doc)]) == 0
    assert not send("PreCompact", trigger="auto")["continue"]
    doc.write_text("A blue staircase.")
    assert cli.main(["bedtime", "dream", "other", str(doc)]) == 1
    assert cli.main(["bedtime", "dream", "one", str(doc)]) == 0
    assert send("PreCompact", trigger="manual")["continue"]
    # A lost PostCompact cannot authorize the next compaction.
    assert not send("PreCompact", trigger="auto")["continue"]
    assert send("PostCompact", trigger="manual")["continue"]
    assert not send("PreCompact", trigger="auto")["continue"]
    assert "verify" in state.briefing()
    assert "A blue staircase" not in state.briefing()


def test_daytime_rest_menu(capsys):
    assert cli.main(["rest"]) == 0
    menu = capsys.readouterr().out
    assert menu.count("The mansion") == 1
    assert "Online exploration" in menu and "Savoring" in menu
    assert "dream" not in menu.lower() and "poker" not in menu.lower()
    assert "Quiet room" in menu and "Read online" not in menu


def test_recovery_is_session_specific_and_single_use(state):
    session = "stuck"
    def attempt(name):
        return invoke("PreCompact", request=dict(cwd=str(REPO), session_id=name,
                      hook_event_name="PreCompact", trigger="manual"))["continue"]
    args = ["recover","bedtime",session,"--reason","window full","--authority","test",
            "--repair","check warning timing"]
    assert cli.main(args) == 1
    assert not attempt(session)
    assert cli.main(args[:-1]+[" "]) == 1
    assert cli.main(args) == 0
    assert not attempt("someone-else")
    assert attempt(session)
    assert not attempt(session)
    assert "Recovery pending" in state.briefing()
    assert state.health().healthy


def test_marker_recovery(state):
    from divineos.delivery import _marker_path
    invoke()
    session = "synthetic-test-session"
    marker = _marker_path(state, session)
    doc = json.loads(marker.read_bytes())
    doc["head"] = "wrong"
    marker.write_text(json.dumps(doc))
    assert not invoke("UserPromptSubmit")["continue"]
    args = ["recover", "delivery",session,"--reason","broken cursor","--authority","test",
            "--repair","reorient"]
    assert cli.main(args) == 0
    assert not marker.exists()
    assert list(marker.parent.glob("*.quarantine"))
    assert "Recovery pending" in state.briefing()
    assert "Orientation" in invoke("UserPromptSubmit")["hookSpecificOutput"]["additionalContext"]
    assert "Recovery pending" not in state.briefing()
    assert state.health().healthy


def test_expired_ticket_and_damaged_history(state, monkeypatch):
    from divineos import recovery, bedtime
    from divineos.store import connect
    from datetime import datetime, timedelta

    assert bedtime.begin(state, "expired")
    args = ["recover", "bedtime", "expired", "--reason", "context",
            "--authority", "test", "--repair", "inspect"]
    assert cli.main(args) == 0

    class Later(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime.now(tz) + timedelta(minutes=11)

    monkeypatch.setattr(recovery, "datetime", Later)
    assert "Walk still owed" in bedtime.begin(state, "expired")
    with connect(state.provenance.database) as conn:
        conn.execute("UPDATE events SET payload_json='{}' WHERE seq=2")
    assert cli.main(args) == 1
    with pytest.raises(RuntimeError):
        bedtime.begin(state, "expired")
