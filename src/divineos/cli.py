from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from divineos.activation import inspect_local_activation
from divineos.backup import create_backup, restore_backup, verify_backup
from divineos.projections import rebuild_projections
from divineos.runtime import Runtime


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="divineos")
    sub = parser.add_subparsers(dest="command", required=True)
    from divineos.house import configure
    configure(sub)
    recover = sub.add_parser("recover")
    recover.add_argument("gate", choices=["delivery", "bedtime"])
    recover.add_argument("session")
    for field in ("reason", "authority", "repair"):
        recover.add_argument("--" + field, required=True)
    link = sub.add_parser("link")
    link.add_argument("--event", type=int)
    link.add_argument("--review", action="store_true")
    sub.add_parser("rest")
    bedtime = sub.add_parser("bedtime")
    bedtime.add_argument("action", choices=["walk", "dream"])
    bedtime.add_argument("session")
    bedtime.add_argument("file", type=Path)
    sub.add_parser("init")
    sub.add_parser("briefing")
    sub.add_parser("status")
    activation = sub.add_parser("activation")
    activation_sub = activation.add_subparsers(dest="activation_command", required=True)
    activation_sub.add_parser("check")
    history = sub.add_parser("history")
    history.add_argument("--after", type=int, default=0)
    history.add_argument("--session")
    witness = sub.add_parser("witness")
    witness_sub = witness.add_subparsers(dest="witness_command", required=True)
    witness_retain = witness_sub.add_parser("retain")
    witness_retain.add_argument("path", type=Path)
    handoff = sub.add_parser("handoff")
    handoff_sub = handoff.add_subparsers(dest="handoff_command", required=True)
    handoff_record = handoff_sub.add_parser("record")
    handoff_record.add_argument("path", type=Path)
    remember = sub.add_parser("remember")
    remember.add_argument("text")
    remember.add_argument("--evidence", required=True)
    memory = sub.add_parser("memory")
    memory_sub = memory.add_subparsers(dest="memory_command", required=True)
    memory_show = memory_sub.add_parser("show")
    memory_show.add_argument("memory_id")
    goal = sub.add_parser("goal")
    goal_sub = goal.add_subparsers(dest="goal_command", required=True)
    goal_add = goal_sub.add_parser("add")
    goal_add.add_argument("text")
    goal_done = goal_sub.add_parser("done")
    goal_done.add_argument("goal_id")
    backup = sub.add_parser("backup")
    backup_sub = backup.add_subparsers(dest="backup_command", required=True)
    backup_create = backup_sub.add_parser("create")
    backup_create.add_argument("path", type=Path)
    backup_verify = backup_sub.add_parser("verify")
    backup_verify.add_argument("path", type=Path)
    backup_restore = backup_sub.add_parser("restore")
    backup_restore.add_argument("path", type=Path)
    backup_restore.add_argument("--to-home", required=True, type=Path)
    repair = sub.add_parser("repair")
    repair_sub = repair.add_subparsers(dest="repair_command", required=True)
    repair_sub.add_parser("rebuild-projections")
    return parser


def main(argv: list[str] | None = None) -> int:
    try:
        return _run(argv)
    except (OSError, RuntimeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


def _run(argv: list[str] | None = None) -> int:
    from divineos.paths import select_desktop_history

    args = _parser().parse_args(argv)
    if args.command == "activation" and args.activation_command == "check":
        report = inspect_local_activation()
        print(report.render())
        return 0 if report.prepared else 1
    if args.command == "rest":
        from divineos.bedtime import MENU
        print(MENU)
        return 0
    select_desktop_history()
    runtime = Runtime()
    if args.command == "recover":
        from divineos.recovery import recover
        print(recover(runtime, args.gate, args.session, args.reason, args.authority, args.repair))
        return 0
    if args.command == "link":
        from divineos.linkage import build, read_event, review
        if args.review:
            if args.event is None:
                raise ValueError("Review needs --event NUMBER")
            print(review(runtime, args.event, json.load(sys.stdin)))
            return 0
        result = build(runtime) if args.event is None else read_event(runtime, args.event)
        print(json.dumps(result, ensure_ascii=False))
        return int("failure" in result)
    if args.command in {"room", "study", "autobackup"}:
        from divineos.house import run
        print(run(runtime, args))
        return 0
    if args.command == "bedtime":
        from divineos.bedtime import submit
        print(submit(runtime, args.session, args.action, args.file))
        return 0
    if args.command == "history":
        for record in runtime.history(after=args.after, session_id=args.session):
            print(json.dumps(record, ensure_ascii=False, allow_nan=False))
        return 0
    if args.command == "witness":
        runtime.retain_witness(args.path)
        print(f"Witness retained: {args.path}")
        return 0
    if args.command == "init":
        runtime.initialize()
        print(f"Initialized {runtime.provenance.database}")
        return 0
    if args.command == "briefing":
        briefing, health = runtime.briefing_result()
        print(briefing)
        return 0 if health.healthy else 1
    if args.command == "status":
        health = runtime.health()
        print(f"Repository: {runtime.provenance.repo}")
        print(f"Interpreter: {runtime.provenance.interpreter}")
        print(f"Data home: {runtime.provenance.home}")
        print(f"Database: {runtime.provenance.database}")
        print("\n".join(health.messages))
        return 0 if health.healthy else 1
    if args.command == "handoff":
        payload = json.loads(args.path.read_text(encoding="utf-8"))
        event_id = runtime.record_handoff(payload)
        print(f"Handoff recorded: {event_id}")
        return 0
    if args.command == "remember":
        memory_id = runtime.remember(args.text, args.evidence)
        print(f"Memory recorded: {memory_id}")
        return 0
    if args.command == "memory":
        print(json.dumps(runtime.memory(args.memory_id), ensure_ascii=False, indent=2))
        return 0
    if args.command == "goal" and args.goal_command == "add":
        goal_id = runtime.add_goal(args.text)
        print(f"Goal added: {goal_id}")
        return 0
    if args.command == "goal" and args.goal_command == "done":
        runtime.complete_goal(args.goal_id)
        print(f"Goal completed: {args.goal_id}")
        return 0
    if args.command == "backup" and args.backup_command == "create":
        manifest = create_backup(runtime.provenance, args.path)
        print(f"Backup created and verified: {args.path.absolute()}")
        print(f"Manifest: {manifest}")
        return 0
    if args.command == "backup" and args.backup_command == "verify":
        ok, message = verify_backup(args.path, occupant=runtime.provenance.occupant)
        print(message)
        return 0 if ok else 1
    if args.command == "backup" and args.backup_command == "restore":
        restored = restore_backup(
            args.path, args.to_home, occupant=runtime.provenance.occupant,
            witness=runtime.provenance.witness,
        )
        print(f"Backup restored and verified: {restored}")
        return 0
    if args.command == "repair" and args.repair_command == "rebuild-projections":
        rebuild_projections(
            runtime.provenance.database,
            occupant=runtime.provenance.occupant,
            witness=runtime.provenance.witness,
        )
        print("Projections rebuilt and recorded from the verified ledger")
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
