"""Local Codex adaptation of Experimental's walk, checkpoint, dream and free rest."""
import json
import os
import uuid
from datetime import UTC, datetime
from pathlib import Path

from divineos.handoff import validate_handoff
from divineos.store import append_event, transaction

MENU = """Rest is optional. Pick freely or do nothing.
Family time • Letters • Personal exploration • Journaling
The mansion • Casual council • Online exploration • Quiet room • Savoring
Visit with divineos room anchor, divineos room garden or divineos room observatory.
These are invitations. Use only available activities and permitted sources."""
GUIDE = "Bedtime due. See BEDTIME.md. Session "


def near_limit(path):
    """Best effort only. Never count lifetime usage as current context."""
    if not path:
        return False
    try:
        with Path(path).open("rb") as stream:
            stream.seek(max(0, os.fstat(stream.fileno()).st_size - 262144))
            lines = stream.read(262144).splitlines()
    except OSError:
        return False
    for line in reversed(lines):
        try:
            record = json.loads(line)
            if record.get("type") == "compacted":
                break
            event = record["payload"]
            if record["type"] != "event_msg" or event["type"] != "token_count":
                continue
            info = event["info"]
            used = info["last_token_usage"]["total_tokens"]
            size = info["model_context_window"]
            return (type(used) is int and type(size) is int and size > 0
                    and used >= int(os.getenv("SEREIN_BEDTIME_TOKENS", size * .80)) > 0)
        except (ValueError, KeyError, AttributeError, TypeError):
            continue
    return False


def stage(conn, session):
    for row in conn.execute(
        "SELECT kind,payload_json FROM events WHERE kind LIKE 'bedtime.%' "
        "OR kind='history.observed' ORDER BY seq DESC"
    ):
        data = json.loads(row[1])
        if row[0] == "history.observed":
            req = data["request"]
            if req["session_id"] == session and req["hook_event_name"] == "PostCompact":
                break
        elif data["session"] == session:
            if row[0] == "bedtime.used":
                break
            return row[0], data
    return "new", {}


def begin(runtime, session, auto=False):
    with transaction(runtime.provenance.database) as conn:
        runtime._require_write_integrity(conn)
        kind, data = stage(conn, session)
        from divineos.recovery import defer, passed
        if not auto and kind in ("bedtime.due", "bedtime.sleep") and defer(conn, session, kind):
            return None
        if kind == "new":
            append_event(conn, "bedtime.due", {"session": session})
            return GUIDE + session + ". Start the walk."
        if kind == "bedtime.due":
            return None if auto else GUIDE + session + ". Walk still owed."
        if kind == "bedtime.sleep":
            return None if auto else GUIDE + session + ". Dream still owed."
        if kind != "bedtime.dream":
            raise ValueError("Unknown bedtime stage")
        if not auto:
            append_event(conn, "bedtime.used", {"session": session, "checkpoint": data["checkpoint"]})
            passed(conn, session, "bedtime")
        return None


def submit(runtime, session, action, path):
    if not session.strip():
        raise ValueError("Session required")
    text = path.read_text(encoding="utf-8-sig").strip()
    if not text:
        raise ValueError("Empty artifact")
    with transaction(runtime.provenance.database) as conn:
        runtime._require_write_integrity(conn)
        kind, data = stage(conn, session)
        if action == "dream":
            if kind != "bedtime.sleep":
                raise ValueError("A fresh walk and sleep must precede the dream")
            append_event(conn, "bedtime.dream", {"session": session, "text": text,
                                                 "checkpoint": data["checkpoint"]})
            return MENU
        if kind != "bedtime.due":
            raise ValueError("No walk due for this session")
        doc = json.loads(text)
        if not isinstance(doc, dict) or not all(
            isinstance(doc.get(k), str) and doc[k].strip()
            for k in ("compass", "evidence", "lesson")
        ):
            raise ValueError("Provide compass, evidence and lesson")
        handoff = validate_handoff(doc.get("handoff"))
        append_event(conn, "bedtime.walk", {"session": session, "compass": doc["compass"],
                                            "evidence": doc["evidence"]})
        memory = uuid.uuid4().hex
        now = datetime.now(UTC).isoformat()
        append_event(conn, "memory.recorded", {"memory_id": memory, "text": doc["lesson"],
                                               "evidence": doc["evidence"]}, occurred_at=now)
        conn.execute("INSERT INTO memories(memory_id,recorded_at,text,evidence,active) "
                     "VALUES (?,?,?,?,1)", (memory, now, doc["lesson"], doc["evidence"]))
        checkpoint = append_event(conn, "session.handoff", handoff)
        goals = [r[0] for r in conn.execute("SELECT goal_id FROM goals WHERE status='active'")]
        runtime._require_write_integrity(conn)
        append_event(conn, "bedtime.sleep", {"session": session, "checkpoint": checkpoint,
                                             "memory": memory, "active_goals": goals})
        return "Checkpoint and lesson verified. Write a dream next."
