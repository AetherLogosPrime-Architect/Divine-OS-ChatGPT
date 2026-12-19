"""Recovery of local workflow state only. Never change trust or hook configuration."""

import json
from datetime import UTC, datetime, timedelta

from divineos.store import append_event, transaction


def latest(conn, session, gate):
    return conn.execute(
        "SELECT kind,payload_json,event_id FROM events WHERE kind LIKE 'recovery.%' "
        "AND json_extract(payload_json,'$.session')=? AND json_extract(payload_json,'$.gate')=? "
        "ORDER BY seq DESC LIMIT 1",
        (session, gate),
    ).fetchone()


def recover(runtime, gate, session, reason, authority, repair):
    from divineos.bedtime import stage
    from divineos.delivery import _marker_path

    if gate not in ("delivery", "bedtime") or not all(
        s.strip() for s in (session, reason, authority, repair)
    ):
        raise ValueError("Supply gate, session, reason, authorization record and repair plan")
    payload = dict(gate=gate, session=session, reason=reason, authority=authority, repair=repair)
    with transaction(runtime.provenance.database) as conn:
        runtime._require_write_integrity(conn)
        if gate == "bedtime":
            kind, _ = stage(conn, session)
            if kind not in ("bedtime.due", "bedtime.sleep"):
                raise ValueError("No incomplete bedtime for this session")
            row = conn.execute(
                "SELECT event_id FROM events WHERE kind='session.handoff' ORDER BY seq DESC LIMIT 1"
            ).fetchone()
            if not row:
                raise ValueError("Record a handoff before emergency compaction")
            payload.update(
                stage=kind,
                stage_id=stage_id(conn, session),
                checkpoint=row[0],
                expires=(datetime.now(UTC) + timedelta(minutes=10)).isoformat(),
            )
            return append_event(conn, "recovery.requested", payload)
        path = _marker_path(runtime, session)
        if not path.is_file() or path.is_symlink():
            raise ValueError("No regular delivery marker for this session")
        ticket = append_event(conn, "recovery.requested", payload)
    # Leave the original intact for diagnosis. A missing cursor triggers full orientation.
    path.rename(path.with_suffix("." + ticket + ".quarantine"))
    return ticket


def stage_id(conn, session):
    return conn.execute(
        "SELECT event_id FROM events WHERE kind LIKE 'bedtime.%' "
        "AND json_extract(payload_json,'$.session')=? ORDER BY seq DESC LIMIT 1",
        (session,),
    ).fetchone()[0]


def defer(conn, session, kind):
    row = latest(conn, session, "bedtime")
    if not row or row[0] != "recovery.requested":
        return False
    request = json.loads(row[1])
    if (
        request["stage"] != kind
        or request["stage_id"] != stage_id(conn, session)
        or datetime.now(UTC) >= datetime.fromisoformat(request["expires"])
    ):
        return False
    append_event(conn, "recovery.used", dict(session=session, gate="bedtime", request=row[2]))
    append_event(
        conn, "bedtime.used", dict(session=session, checkpoint=request["checkpoint"], deferred=True)
    )
    return True


def passed(conn, session, gate):
    row = latest(conn, session, gate)
    if row and row[0] in ("recovery.requested", "recovery.used"):
        append_event(conn, "recovery.passed", dict(session=session, gate=gate, previous=row[2]))


def outstanding(conn):
    return [
        (r[0], r[1])
        for r in conn.execute(
            "SELECT json_extract(payload_json,'$.gate') AS gate, "
            "json_extract(payload_json,'$.session') AS session FROM events "
            "WHERE kind LIKE 'recovery.%' GROUP BY gate,session "
            "HAVING MAX(seq)>MAX(CASE WHEN kind='recovery.passed' THEN seq ELSE 0 END)"
        )
    ]
