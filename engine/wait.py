"""The wait: the table holds an open ask until the seat answers.

The poker table's wait wakes a seat only on its turn. Here a seat has two reasons to wake: it is my
turn, or something is addressed to me. A trade offer or a Just Say NO is addressed to a seat that is
not on turn, so the table holds the ask and the seat's wait asks the table `addressed_to(seat)`.

Every opening and every answer is an event, so a game saved mid-window resumes with the same asks
still open (`Table.replay`). A window with no asks never opens: nobody waits. A second window may
open while the first is still being answered (a Just Say NO answered by a Just Say NO).

Not here yet, named plainly: applying a played card's effect (a window only asks and records the
answer), the timeout question (the table never times a human out, so there is none), and the
simultaneous-secret-choice machine that auctions, votes and duels will share.
"""

from engine.event_log import EventLog


class WaitError(ValueError):
    """An answer the table refuses."""


class Table:
    def __init__(self, log: EventLog):
        self.log = log
        self._open: dict = {}  # ask id -> ask
        self._outstanding: dict = {}  # window id -> number of asks not yet answered
        self._windows_opened = 0
        self._answers: dict = {}  # window id -> [(seat, card, play), ...] in answer order

    @classmethod
    def replay(cls, log: EventLog) -> "Table":
        """Rebuild the open asks from the log alone. Applies what was recorded; appends nothing."""
        table = cls(log)
        for event in log.events():
            if event["type"] == "WINDOW_OPENED":
                table._windows_opened = max(table._windows_opened, event["window"] + 1)
                table._outstanding[event["window"]] = len(event["asks"])
                for ask in event["asks"]:
                    table._open[ask["id"]] = ask
            elif event["type"] == "WINDOW_ANSWERED":
                table._open.pop(event["ask"], None)
                table._outstanding[event["window"]] -= 1
                table._answers.setdefault(event["window"], []).append(
                    (event["seat"], event["card"], event["play"])
                )
        return table

    def answers(self, window: int) -> list:
        """What each asked seat answered in this window: [(seat, card, play)], in answer order."""
        return list(self._answers.get(window, []))

    def open_window(self, about: dict, asks: list) -> int | None:
        """Hold an ask for each seat in `asks`. Returns the window id, or None if nobody is asked."""
        if not asks:
            return None
        window = self._windows_opened
        self._windows_opened += 1
        records = [
            {"id": f"w{window}-{index}", "window": window, "seat": ask.seat, "card": ask.card,
             "trigger": ask.trigger}
            for index, ask in enumerate(asks)
        ]
        self.log.append("WINDOW_OPENED", window=window, about=about, asks=records)
        for record in records:
            self._open[record["id"]] = record
        self._outstanding[window] = len(records)
        return window

    def blocked(self) -> bool:
        """True while any ask is open: the table does not move on until every seat has answered."""
        return bool(self._open)

    def asks_for(self, seat: str) -> list:
        return [ask for ask in self._open.values() if ask["seat"] == seat]

    def addressed_to(self, seat: str) -> bool:
        """The second reason a seat wakes: something is addressed to it."""
        return bool(self.asks_for(seat))

    def answer(self, seat: str, ask_id: str, play: bool) -> None:
        ask = self._open.get(ask_id)
        if ask is None:
            raise WaitError(f"no open ask {ask_id!r}: it was never opened or is already answered")
        if ask["seat"] != seat:
            raise WaitError(f"ask {ask_id!r} is addressed to {ask['seat']}, not {seat}")
        self.log.append(
            "WINDOW_ANSWERED",
            seat=seat,
            ask=ask_id,
            window=ask["window"],
            card=ask["card"],
            play=play,
        )
        del self._open[ask_id]
        self._answers.setdefault(ask["window"], []).append((seat, ask["card"], play))
        self._outstanding[ask["window"]] -= 1
        if self._outstanding[ask["window"]] == 0:
            self.log.append("WINDOW_CLOSED", window=ask["window"])
