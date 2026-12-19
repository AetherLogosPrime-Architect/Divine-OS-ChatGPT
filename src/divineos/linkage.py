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


def read_event(runtime, seq):
    with read_connection(runtime.provenance.database) as conn:
        conn.execute("BEGIN")
        health = runtime._health_on(conn)
        if not health.healthy:
            raise RuntimeError("; ".join(health.messages))
        row = conn.execute(
            "SELECT payload_json FROM events WHERE seq=? AND kind='history.observed'", (seq,)
        ).fetchone()
        if row:
            req = json.loads(row[0])["request"]
            field = {"UserPromptSubmit": "prompt", "Stop": "last_assistant_message"}.get(
                req["hook_event_name"]
            )
            if field and isinstance(req.get(field), str):
                return {"event": seq, "field": field, "text": req[field]}
        raise ValueError("No conversation text at this event")
