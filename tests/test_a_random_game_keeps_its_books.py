"""A seeded random game: every seat buys what it can and pays what it owes, for two hundred moves.

Two invariants a hand-picked test cannot give: (1) the books balance, meaning cash plus the price
of every deed bought equals what the seats started with, at every point (rent only moves money
between seats, a purchase turns cash into a deed, and nothing is made or lost); (2) a game rebuilt
from its log alone is exactly the same game, positions, cash and owners, without rolling again.
"""

import random

from engine.deeds import Deed, DeedTable
from engine.event_log import EventLog
from engine.game import Game, GameError
from engine.main_board import MAIN_LANES, main_board

SEATS = ["aether", "aria", "andrew"]
START_CASH = 1500


def _table():
    table = DeedTable()
    for index in range(16, 32):  # a stretch of the middle lane carries deeds
        name = f"deed-{index}"
        table.add_deed(Deed(name, f"group-{index // 4}", price=40 + index, rents=[2 + index // 4] * 7))
        table.place(name, ("middle", index))
    return table


def _play(tmp_path, seed, moves=200):
    rng = random.Random(seed)
    log = EventLog.create(tmp_path / f"g{seed}.jsonl", rules_version="faithful-1")
    game = Game(
        log=log, deeds=_table(), seats=SEATS, starting_cash=START_CASH, board=main_board(), start=("middle", 15)
    )
    refused = 0
    for turn in range(moves):
        seat = SEATS[turn % len(SEATS)]
        landing = game.move_seat(
            seat,
            rng=lambda: rng.randint(1, 6),
            choose_lane=lambda options: rng.choice(sorted(options)),
        )
        if landing.deed is None:
            continue
        if landing.deed.owner is None:
            game.buy(seat, landing.square)
        else:
            try:
                game.pay_rent(seat, landing.square)
            except GameError:
                refused += 1
        books = sum(game.cash.values()) + sum(d.price for d in game.deeds.deeds.values() if d.owner)
        assert books == START_CASH * len(SEATS), f"books out of balance at move {turn}"
    return game, refused


def test_the_books_balance_at_every_move_of_a_random_game(tmp_path):
    for seed in (1, 2, 3):
        game, _ = _play(tmp_path, seed)
        assert sum(game.cash.values()) + sum(
            d.price for d in game.deeds.deeds.values() if d.owner
        ) == START_CASH * len(SEATS)


def test_every_seat_stays_on_a_real_square_of_a_real_lane(tmp_path):
    game, _ = _play(tmp_path, 7)
    for position in game.positions.values():
        assert position.lane in MAIN_LANES
        assert 0 <= position.index < MAIN_LANES[position.lane]


def test_a_game_rebuilt_from_its_log_is_exactly_the_same_game(tmp_path):
    for seed in (1, 2, 3):
        game, _ = _play(tmp_path, seed)
        replayed = Game.replay(
            EventLog.open(tmp_path / f"g{seed}.jsonl"), deeds=_table(), board=main_board()
        )
        assert replayed.cash == game.cash
        assert replayed.positions == game.positions
        assert {n: d.owner for n, d in replayed.deeds.deeds.items()} == {
            n: d.owner for n, d in game.deeds.deeds.items()
        }


def _play_whole_turns(tmp_path, seed, turns=120):
    rng = random.Random(seed)
    log = EventLog.create(tmp_path / f"t{seed}.jsonl", rules_version="faithful-1")
    game = Game(
        log=log,
        deeds=_table(),
        seats=SEATS,
        starting_cash=START_CASH,
        board=main_board(),
        start=("middle", 8),
    )
    for turn in range(turns):
        seat = SEATS[turn % len(SEATS)]
        if game.in_jail[seat]:
            continue  # the jail board is not built, so a jailed seat sits out
        try:
            game.take_turn(
                seat,
                rng=lambda: rng.randint(1, 6),
                choose_lane=lambda options: rng.choice(sorted(options)),
                buy_decision=lambda deed: True,
                triple_destination=lambda: (rng.choice(["outer", "middle", "third", "core"]), 0),
            )
        except GameError:
            pass  # an unpayable rent is refused loudly; the books must still balance
        books = sum(game.cash.values()) + sum(d.price for d in game.deeds.deeds.values() if d.owner)
        assert books == START_CASH * len(SEATS), f"books out of balance at turn {turn}"
    return game


def test_whole_turns_keep_the_books_and_replay_exactly(tmp_path):
    for seed in (1, 2, 3, 4):
        game = _play_whole_turns(tmp_path, seed)
        replayed = Game.replay(
            EventLog.open(tmp_path / f"t{seed}.jsonl"), deeds=_table(), board=main_board()
        )
        assert replayed.cash == game.cash
        assert replayed.positions == game.positions
        assert replayed.in_jail == game.in_jail
        assert {n: d.owner for n, d in replayed.deeds.deeds.items()} == {
            n: d.owner for n, d in game.deeds.deeds.items()
        }


def test_whole_turns_actually_exercise_the_speed_die_doubles_and_jail(tmp_path):
    kinds: set = set()
    for seed in range(1, 40):
        kinds |= {e["type"] for e in _play_whole_turns(tmp_path, seed, turns=60).log.events()}
    assert {"BONUS_PENDING", "SENT_TO_JAIL"} <= kinds


def test_the_game_actually_did_something_so_the_invariants_are_not_vacuous(tmp_path):
    game, _ = _play(tmp_path, 1)
    kinds = [e["type"] for e in game.log.events()]
    assert kinds.count("MOVED") == 200
    assert kinds.count("PROPERTY_BOUGHT") > 0
    assert kinds.count("RENT_PAID") > 0
