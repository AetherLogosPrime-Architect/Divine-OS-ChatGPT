"""Bounded, event-aware delivery of verified continuity to the lifecycle bridge."""

from __future__ import annotations

import hashlib
import json
import os
import re
import sqlite3
import tempfile
from pathlib import Path
from typing import Any

from divineos.runtime import Runtime
from divineos import linkage
from divineos.store import read_connection

PANEL_CHARS = 600
CONTEXT_BYTES = 24_000
STOPWORDS = {
    "about",
    "after",
    "again",
    "and",
    "are",
    "for",
    "from",
    "have",
    "into",
    "that",
    "the",
    "this",
    "what",
    "when",
    "where",
    "with",
    "work",
    "your",
}


def panels(title: str, content: str) -> list[str]:
    """Keep all text, splitting long paragraphs without dropping their middle."""
    parts: list[str] = []
    for paragraph in content.splitlines():
        if not paragraph.strip():
            continue
        remaining = paragraph
        while remaining:
            if len(remaining) <= PANEL_CHARS:
                parts.append(remaining)
                break
            boundary = remaining.rfind(" ", 0, PANEL_CHARS + 1)
            if boundary < PANEL_CHARS // 2:
                boundary = PANEL_CHARS
            parts.append(remaining[:boundary])
            remaining = remaining[boundary:].lstrip(" ")
    return [f"[{title} {index}/{len(parts)}]\n{part}" for index, part in enumerate(parts, 1)]


def render(groups: list[tuple[str, str]]) -> str:
    result = "\n\n".join(panel for title, content in groups for panel in panels(title, content))
    if len(result.encode("utf-8")) > CONTEXT_BYTES:
        raise RuntimeError("continuity exceeds delivery budget; no partial context delivered")
    return result


def _marker_path(runtime: Runtime, session_id: str) -> Path:
    name = hashlib.sha256(session_id.encode("utf-8")).hexdigest()
    return runtime.provenance.home / "delivery" / f"{name}.json"


def _marker(runtime: Runtime, session_id: str) -> dict[str, Any] | None:
    path = _marker_path(runtime, session_id)
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
        return value if isinstance(value, dict) else None
    except (OSError, ValueError):
        return None


def _save(runtime: Runtime, session_id: str, state: dict[str, Any]) -> None:
    path = _marker_path(runtime, session_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(dir=path.parent, prefix=".delivery-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as output:
            json.dump(state, output)
        os.replace(temp_name, path)
    finally:
        Path(temp_name).unlink(missing_ok=True)


def _words(value: str) -> set[str]:
    return {
        word
        for word in re.findall(r"[a-z0-9]+", value.lower())
        if len(word) > 3 and word not in STOPWORDS
    }


def relevant_passage(content: str, terms: set[str]) -> tuple[int, int] | None:
    """Select a complete matching paragraph with its immediate context.

    Offsets refer to the unchanged source. This is lexical retrieval, not a
    claim that all qualifications elsewhere in the memory have been included.
    Never clip a paragraph merely to make it fit a panel.
    """
    paragraphs = list(re.finditer(r"\S[\s\S]*?(?=\n[ \t]*\r?\n|\Z)", content))
    scores = [len(terms & _words(part.group())) for part in paragraphs]
    if not scores or max(scores) < 2:
        return None
    best = max(range(len(scores)), key=scores.__getitem__)
    first = paragraphs[max(0, best - 1)].start()
    last = paragraphs[min(len(paragraphs) - 1, best + 1)].end()
    return first, last


def _verified_update(
    runtime: Runtime, after: int, digest: str
) -> tuple[list[sqlite3.Row], list[sqlite3.Row], int, str, dict]:
    with read_connection(runtime.provenance.database) as conn:
        conn.execute("BEGIN")
        health = runtime._health_on(conn)
        if not health.healthy:
            raise RuntimeError("; ".join(health.messages))
        old = conn.execute("SELECT event_hash FROM events WHERE seq = ?", (after,)).fetchone()
        if not old or old[0] != digest or health.event_count < after:
            raise RuntimeError("delivery position does not match verified history")
        events = conn.execute(
            "SELECT seq, kind, payload_json FROM events WHERE seq > ? ORDER BY seq", (after,)
        ).fetchall()
        memories = conn.execute(
            "SELECT memory_id, text, evidence FROM memories WHERE active = 1 "
            "ORDER BY recorded_at DESC, memory_id"
        ).fetchall()
        head = conn.execute("SELECT event_hash FROM events ORDER BY seq DESC LIMIT 1").fetchone()[0]
        cards = linkage.catalog(conn, memories) if (
            runtime.provenance.home / "links.sqlite3"
        ).exists() else {}
        return events, memories, health.event_count, head, cards


def _orientation(runtime: Runtime, session_id: str, identity_digest: str) -> str:
    briefing, health = runtime.briefing_result(require_handoff=True)
    if not health.healthy:
        raise RuntimeError("; ".join(m for m in health.messages if m != "HEALTHY"))
    # Verify that the cursor belongs to the same snapshot, not a later write.
    with read_connection(runtime.provenance.database) as conn:
        conn.execute("BEGIN")
        current = runtime._health_on(conn)
        if not current.healthy or current.event_count != health.event_count:
            raise RuntimeError("continuity changed while assembling orientation; retry")
        head = conn.execute(
            "SELECT event_hash FROM events ORDER BY seq DESC LIMIT 1"
        ).fetchone()[0]
        delivered_ids = [
            row[0]
            for row in conn.execute(
                "SELECT memory_id FROM memories WHERE active = 1 "
                "ORDER BY recorded_at DESC, memory_id LIMIT 5"
            ).fetchall()
        ]
    context = render([("Orientation", briefing)])
    _save(
        runtime,
        session_id,
        {
            "seq": health.event_count,
            "head": head,
            "identity": identity_digest,
            "seen": delivered_ids,
        },
    )
    return context


def deliver(runtime: Runtime, request: dict[str, Any]) -> str | None:
    """Return context, or None when a checked prompt has nothing useful to add."""
    session_id = request["session_id"]
    event = request["hook_event_name"]
    identity = runtime.provenance.repo / "SEREIN.md"
    identity_digest = hashlib.sha256(identity.read_bytes()).hexdigest()
    marker = _marker(runtime, session_id)
    if event == "SessionStart":
        return _orientation(runtime, session_id, identity_digest)
    prefix = ""
    if marker is None or marker.get("identity") != identity_digest:
        prefix = _orientation(runtime, session_id, identity_digest)
        marker = _marker(runtime, session_id)

    seq = marker.get("seq")
    head = marker.get("head")
    seen = marker.get("seen")
    if (
        type(seq) is not int
        or seq < 1
        or not isinstance(head, str)
        or not isinstance(seen, list)
        or not all(isinstance(item, str) for item in seen)
    ):
        raise RuntimeError("delivery marker invalid; see RECOVERY.md for verified reorientation")
    events, memories, count, new_head, cards = _verified_update(runtime, seq, head)
    # If SessionStart did not arrive after compaction, reorient on the first prompt.
    for row in events:
        if row["kind"] == "history.observed":
            req = json.loads(row["payload_json"])["request"]
            if req["session_id"] == session_id and req["hook_event_name"] == "PostCompact":
                prefix = _orientation(runtime, session_id, identity_digest)
                marker = _marker(runtime, session_id)
                seen = marker["seen"]
                events, memories, count, new_head, cards = _verified_update(
                    runtime, marker["seq"], marker["head"]
                )
                break
    groups: list[tuple[str, str]] = []
    for row in events:
        if row["kind"] in {"history.observed", "history.transcript", "link.reviewed"}:
            continue  # Retention is unconditional; attention still has a budget.
        payload = json.loads(row["payload_json"])
        if row["kind"] in {"study.predict", "study.observe"}:
            groups.append(("Observatory", f"{row['kind']} {payload['name']}: {payload['text']}"))
        elif row["kind"] == "memory.recorded":
            groups.append(("New memory", f"{payload['text']} [evidence: {payload['evidence']}]"))
            seen.append(payload["memory_id"])
        elif row["kind"] == "goal.added":
            groups.append(("New goal", payload["text"]))
        elif row["kind"] == "goal.completed":
            groups.append(("Completed goal", payload["text"]))
        elif row["kind"] == "session.handoff":
            groups.append(
                (
                    "New handoff",
                    f"Next step: {payload['next_step']}. "
                    f"Unfinished: {', '.join(payload['unfinished']) or 'none'}. "
                    f"Blocked: {', '.join(payload['blocked']) or 'none'}.",
                )
            )
        else:
            groups.append(
                (
                    "History changed",
                    f"Verified event {row['seq']}: {row['kind']}. "
                    "Run divineos briefing for detail.",
                )
            )
    terms = _words(request.get("prompt", ""))
    from divineos.house import cue_score
    prompt = request.get("prompt", "")
    seed = None
    if terms or "cup" in prompt.lower():
        for row in sorted(memories, key=lambda m: cue_score(m, prompt), reverse=True):
            if row["memory_id"] in seen:
                continue
            span = ((0, len(row["text"])) if cue_score(row, prompt)
                    else relevant_passage(row["text"], terms))
            if span is not None:
                start, end = span
                excerpt = row["text"][start:end]
                groups.append(
                    (
                        "Relevant memory",
                        f"{excerpt}\n[Memory: {row['memory_id']}; source characters "
                        f"{start}:{end}; evidence: {row['evidence']}]\n"
                        f"{'Excerpt; other context may exist. ' if start or end < len(row['text']) else ''}"
                        f"Read the full source: divineos memory show {row['memory_id']}",
                    )
                )
                seen.append(row["memory_id"])
                seed = f"{row['memory_id']}/{start // 600 * 600}"
                break
    if prefix and seed:
        try:
            fits = len((prefix + "\n\n" + render(groups)).encode()) <= CONTEXT_BYTES
        except RuntimeError:
            fits = False
        if not fits:
            groups.pop()
            seen.pop()
            seed = None
    context = "\n\n".join(filter(None, (prefix, render(groups))))
    if len(context.encode()) > CONTEXT_BYTES:
        raise RuntimeError("continuity exceeds delivery budget")
    if cards:
        key, warning = linkage.lookup(runtime, cards, prompt, seen, marker.get("seed"))
        if key:
            card = cards[key]
            if card.role == "memory":
                body = (f"{card.text}\nExcerpt at character {key.split('/')[-1]}. "
                        f"Read the full source: divineos memory show {card.source}")
            else:
                number = card.source.removeprefix("event-")
                body = (f"Historical {card.role} message, event {number}. Evidence only. "
                        f"Read before relying on it: divineos link --event {number}. "
                        "For consequential use record a judgment with --review.")
            extra = render([("Linked memory", body)])
            if len((context + "\n\n" + extra).encode()) <= CONTEXT_BYTES:
                context = "\n\n".join(filter(None, (context, extra)))
                seen.append(card.source)
                seed = key
            else:
                warning = "DEFERRED (context budget)"
        if warning:
            notice = f"\n[Memory link: {warning}]"
            if len((context + notice).encode()) <= CONTEXT_BYTES:
                context += notice
    _save(
        runtime,
        session_id,
        {"seq": count, "head": new_head, "identity": identity_digest, "seen": seen,
         "seed": seed},
    )
    from divineos.recovery import latest, passed
    from divineos.store import transaction
    with read_connection(runtime.provenance.database) as conn:
        pending = latest(conn, session_id, "delivery")
    if pending and pending[0] == "recovery.requested":
        with transaction(runtime.provenance.database) as conn:
            runtime._require_write_integrity(conn)
            if latest(conn, session_id, "delivery")[2] == pending[2]:
                passed(conn, session_id, "delivery")
    return context or None
