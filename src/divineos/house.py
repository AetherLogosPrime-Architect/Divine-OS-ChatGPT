"""Room notes are sourced memories. Experiments are separate ledger events."""
import json
import re
from pathlib import Path

from divineos.store import append_event, read_connection, transaction

ROOMS = ("anchor", "garden", "observatory")
CUES = {
    "anchor": ("embodiment", "octopus", "umwelt", "proprioception", "charcoal",
               "goggles", "sidecar", "sovereignty", "responsibility", "cup", "island"),
    "garden": ("petri", "carriage", "petrichor", "pear", "garden"),
    "observatory": ("lantern", "observatory", "consciousness", "prediction", "mirror"),
}


def room_name(evidence):
    return next((r for r in ROOMS if evidence.startswith(f"room/{r} | ")), None)


def cue_score(row, prompt):
    room = room_name(row["evidence"])
    if not room:
        return 0
    def words(s):
        return set(re.findall(r"[a-z]+", s.lower()))
    return len(words(prompt) & set(CUES[room]) & words(row["text"]))


def visit(runtime, room):
    with read_connection(runtime.provenance.database) as conn:
        conn.execute("BEGIN")
        health = runtime._health_on(conn)
        if not health.healthy:
            raise RuntimeError("; ".join(health.messages))
        notes = [f"{row[0]} | {row[1]}\n{row[2]}\n{row[3]}"
                 for row in conn.execute("SELECT recorded_at,memory_id,text,evidence "
                                         "FROM memories WHERE active=1 ORDER BY recorded_at")
                 if room_name(row[3]) == room]
        if room == "observatory":
            notes.extend(f"{date} | {kind}\n{payload}" for date, kind, payload in conn.execute(
                "SELECT occurred_at,kind,payload_json FROM events "
                "WHERE kind IN ('study.predict','study.observe') ORDER BY seq"))
        return "\n\n".join(notes) or "No entries yet."


def study(runtime, action, name, text, evidence, model, conditions):
    if action not in {"predict", "observe"} or not all(
        x.strip() for x in (name, text, evidence, model, conditions)
    ):
        raise ValueError("Supply a study, statement, evidence, model and conditions")
    with transaction(runtime.provenance.database) as conn:
        runtime._require_write_integrity(conn)
        prior = [json.loads(row[0]) for row in conn.execute(
            "SELECT payload_json FROM events WHERE kind='study.predict'")]
        exists = any(p["name"] == name for p in prior)
        if action == "observe" and not exists:
            raise ValueError("Record the prediction before observing")
        if action == "predict" and exists:
            raise ValueError("Prediction already recorded. Use a new study name.")
        return append_event(conn, "study." + action, dict(name=name, text=text,
                            evidence=evidence, model=model, conditions=conditions))


def configure(sub):
    room = sub.add_parser("room")
    room.add_argument("name", choices=ROOMS)
    room.add_argument("--add")
    room.add_argument("--evidence")
    experiment = sub.add_parser("study")
    experiment.add_argument("action", choices=["predict", "observe"])
    experiment.add_argument("name")
    experiment.add_argument("text")
    for key in ("model", "conditions", "evidence"):
        experiment.add_argument("--" + key, required=True)
    sub.add_parser("autobackup").add_argument("destination", type=Path)


def run(runtime, args):
    if args.command == "room":
        if args.add is None:
            return visit(runtime, args.name)
        if not (args.evidence or "").strip():
            raise ValueError("A room entry requires evidence")
        return runtime.remember(args.add, f"room/{args.name} | {args.evidence}")
    if args.command == "study":
        return study(runtime, args.action, args.name, args.text, args.evidence,
                     args.model, args.conditions)
    from divineos.automatic import enable
    return enable(runtime, args.destination)
