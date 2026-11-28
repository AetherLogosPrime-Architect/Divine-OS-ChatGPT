"""No seat reads the raw log: each seat, and the host, reads a projection of it.

Dad (2026-11-28): he sees everything of everyone's except the hidden cards, and so does every seat.
The log carries card ids, so a projection redacts them. Decided rules:

- WINDOW_OPENED: the addressed seat sees its own asks (with the card). Everyone else, the host
  included, sees only that a window opened about an event. The NUMBER of asks is hidden as well,
  since how many seats hold a fitting card is itself a leak.
- WINDOW_ANSWERED: playing a card is public (it is revealed by being played); passing is seen only
  by the seat that passed, so nobody learns who was holding something by who said no.
- Everything else is public.
- The host is a viewer who holds no hand: he sees what a seat that was not addressed sees.

A projection never changes the log and never returns the raw event objects it redacts. It is the
only way anything outside the engine should read a game. Not here yet, named plainly: the same
redaction for cards drawn and held (no deck exists yet), per-seat notes, and the plain-words
rendering for Dad (a projection is still ids, not sentences).
"""

import copy

HOST = "__host__"


def project(events, viewer: str):
    """Yield the events as `viewer` is allowed to see them."""
    for event in events:
        kind = event["type"]
        if kind == "WINDOW_OPENED":
            shown = copy.deepcopy(event)
            shown["asks"] = [ask for ask in shown["asks"] if ask["seat"] == viewer]
            if not shown["asks"]:
                del shown["asks"]
            yield shown
        elif kind == "WINDOW_ANSWERED":
            if event["play"] or event["seat"] == viewer:
                yield copy.deepcopy(event)
        else:
            yield copy.deepcopy(event)
