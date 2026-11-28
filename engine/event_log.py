"""The game is one append-only event log: a save is the log so far, a resume replays it.

Dice are events. A roll is rolled once, recorded with its values, and never rolled again; a replay
reads the values back, or a resume would play a different game. The first event carries the rules'
version, because a rule fixed later changes what an old event meant. The file is hash-chained, so
an edited or removed past is detected when the game is reopened. A mistaken move is undone by a
new event, never by an edit.
"""

import hashlib
import json
import random
from pathlib import Path


class LogTampered(ValueError):
    """The log's past does not match its own chain."""


def _digest(body: dict, prev_hash: str) -> str:
    text = json.dumps(body, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256((prev_hash + text).encode("utf-8")).hexdigest()


class EventLog:
    def __init__(self, path: Path, lines: list):
        self.path = path
        self._events = lines

    @classmethod
    def create(cls, path, rules_version: str) -> "EventLog":
        path = Path(path)
        if path.exists():
            raise FileExistsError(f"a game already exists at {path}")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("", encoding="utf-8")
        log = cls(path, [])
        log.append("GAME_STARTED", rules_version=rules_version)
        return log

    @classmethod
    def open(cls, path) -> "EventLog":
        path = Path(path)
        events: list = []
        prev = ""
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines()):
            if not line.strip():
                continue
            event = json.loads(line)
            claimed = event.pop("hash", None)
            if event.get("seq") != number:
                raise LogTampered(f"event {number} carries seq {event.get('seq')}: one is missing or moved")
            if claimed != _digest(event, prev):
                raise LogTampered(f"event {number} does not match its own hash: the past was edited")
            event["hash"] = claimed
            events.append(event)
            prev = claimed
        return cls(path, events)

    def events(self):
        return iter(list(self._events))

    def append(self, event_type: str, **fields) -> dict:
        prev = self._events[-1]["hash"] if self._events else ""
        body = {"seq": len(self._events), "type": event_type, **fields}
        event = {**body, "hash": _digest(body, prev)}
        with self.path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(event, sort_keys=True) + "\n")
        self._events.append(event)
        return event

    def roll_dice(self, seat: str, sides: list, rng=None) -> list:
        """Roll once, record the values, return them. `rng` is one die at a time, for tests."""
        pick = rng if rng is not None else None
        if pick is None:
            values = [random.randint(1, s) for s in sides]
        else:
            values = [pick() for _ in sides]
        self.append("DICE_ROLLED", seat=seat, sides=sides, values=values)
        return values
