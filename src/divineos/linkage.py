"""Retrieve only from a verified snapshot. Cache holds vectors, never authoritative text."""

import hashlib
import json
import subprocess
import sys
from dataclasses import dataclass

from divineos.store import read_connection


@dataclass(frozen=True)
class Card:
    source: str
    text: str
    role: str


def catalog(conn, memories):
    cards = {}

    def add(source, text, role):
        # Overlap long passages so the middle can independently trigger recall.
        for start in range(0, len(text), 600):
            part = text[start : start + 800]
            if part.strip():
                cards[f"{source}/{start}"] = Card(source, part, role)
            if start + 800 >= len(text):
                break

    for row in memories:
        add(row["memory_id"], row["text"], "memory")
    for seq, body in conn.execute(
        "SELECT seq,payload_json FROM events WHERE kind='history.observed' "
        "AND json_extract(payload_json,'$.request.hook_event_name') IN ('UserPromptSubmit','Stop') "
        "ORDER BY seq DESC"
    ):
        req = json.loads(body)["request"]
        user = req["hook_event_name"] == "UserPromptSubmit"
        text = req.get("prompt" if user else "last_assistant_message")
        if isinstance(text, str) and len(text.strip()) >= 20:
            add(f"event-{seq}", text, "user" if user else "assistant")
    return cards


def worker(runtime, cards, **options):
    cmd = [sys.executable, "-I", "-X", "utf8", "-m", "divineos.link_worker"]
    keys = {k: hashlib.sha256(v.text.encode()).hexdigest() for k, v in cards.items()}
    job = dict(path=str(runtime.provenance.home / "links.sqlite3"), keys=keys, **options)
    try:
        result = subprocess.run(
            cmd,
            input=json.dumps(job),
            capture_output=True,
            encoding="utf8",
            check=True,
            timeout=12 if "texts" in job else 4,
        )
        return json.loads(result.stdout)
    except subprocess.TimeoutExpired:
        return {"failure": "TIMEOUT"}
    except (OSError, ValueError, subprocess.CalledProcessError):
        return {"failure": "ERROR"}


def build(runtime, limit=128):
    with read_connection(runtime.provenance.database) as conn:
        conn.execute("BEGIN")
        health = runtime._health_on(conn)
        if not health.healthy:
            raise RuntimeError("; ".join(health.messages))
        cards = catalog(conn, conn.execute("SELECT memory_id,text FROM memories WHERE active=1"))
    return worker(runtime, cards, texts={k: v.text for k, v in cards.items()}, limit=limit)


def lookup(runtime, cards, prompt, seen, seed):
    if not prompt.strip() or not (runtime.provenance.home / "links.sqlite3").exists():
        return None, None
    result = worker(runtime, cards, prompt=prompt[:3000], seed=seed)
    if "failure" in result:
        return None, result["failure"]
    status = "STALE_INDEX" if result["missing"] > 10 else None
    scores = result["scores"]
    excluded = set(seen)
    for key in scores:
        card = cards[key]
        if card.role == "user" and card.text.strip() in prompt:
            excluded.add(card.source)
    for key in sorted(scores, key=scores.get, reverse=True):
        card = cards[key]
        if card.source in excluded or card.text.strip() == prompt.strip():
            continue
        return key, status
    return None, status


def _window(conn, seq):
    row = conn.execute(
        "SELECT payload_json FROM events WHERE seq=? AND kind='history.observed'", (seq,)
    ).fetchone()
    if not row:
        raise ValueError("No observation at this event")
    session = json.loads(row[0])["request"]["session_id"]
    turns = []
    for n, digest, body in conn.execute(
        "SELECT seq,event_hash,payload_json FROM events WHERE kind='history.observed' "
        "AND json_extract(payload_json,'$.request.session_id')=? "
        "AND json_extract(payload_json,'$.request.hook_event_name') IN ('UserPromptSubmit','Stop') "
        "ORDER BY seq",
        (session,),
    ):
        req = json.loads(body)["request"]
        user = req["hook_event_name"] == "UserPromptSubmit"
        field = "prompt" if user else "last_assistant_message"
        text = req.get(field)
        if isinstance(text, str) and text.strip():
            turns.append(
                dict(
                    event=n,
                    role="user" if user else "assistant",
                    field=field,
                    text=text,
                    digest=digest,
                )
            )
    for i, turn in enumerate(turns):
        if turn["event"] == seq:
            nearby = turns[max(0, i - 1) : i + 2]
            stamp = hashlib.sha256("".join(t["digest"] for t in nearby).encode()).hexdigest()
            return dict(
                **turn,
                before=turns[i - 1] if i else None,
                after=turns[i + 1] if i + 1 < len(turns) else None,
                window=stamp,
            )
    raise ValueError("No conversation text at this event")


def read_event(runtime, seq):
    with read_connection(runtime.provenance.database) as conn:
        conn.execute("BEGIN")
        health = runtime._health_on(conn)
        if not health.healthy:
            raise RuntimeError("; ".join(health.messages))
        return _window(conn, seq)


def review(runtime, seq, judgment):
    """Check evidence and attribution, leaving interpretation to the reviewer."""
    from divineos.store import transaction, append_event

    fields = {"window", "role", "quote", "decision", "reason"}
    if (
        not isinstance(judgment, dict)
        or set(judgment) != fields
        or not all(isinstance(v, str) and v.strip() for v in judgment.values())
    ):
        raise ValueError("Supply window, role, quote, decision and reason as nonempty strings")
    if judgment["decision"] not in ("use", "reject", "uncertain"):
        raise ValueError("Choose use, reject or uncertain")
    with transaction(runtime.provenance.database) as conn:
        runtime._require_write_integrity(conn)
        source = _window(conn, seq)
        if source["window"] != judgment["window"]:
            raise ValueError("Conversation context changed. Read this event again.")
        if source["role"] != judgment["role"]:
            raise ValueError("Speaker differs. Check the central event's role.")
        if judgment["quote"] not in source["text"]:
            if judgment["quote"].casefold() in source["text"].casefold():
                raise ValueError("Capitalization differs. Copy the exact quote from the event.")
            raise ValueError("Quote absent. Check the central event and its punctuation.")
        return append_event(conn, "link.reviewed", dict(event=seq, **judgment))
