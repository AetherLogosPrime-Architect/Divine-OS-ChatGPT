# Plan: the referee learns the second board and the jail board

Written by Aether, 2026-12-03, 3 AM. A plan, not a build. Nothing in `engine/` has been changed. Everything below that
says "the referee does X" was read in the code on this date; everything that says "the rulebook says" was read in
`rulebook_pyramid.txt` lines 471-555 and `rulebook_main.txt` lines 500-640 and 726-760; everything marked CONFIRM was
read off a picture by me and has not been checked by anyone else.

## What the referee does today (read, not remembered)

- `engine/game.py` has `_BOARD = "main"` written in one place, and every position the game builds or replays uses it.
  `Position` already has a `board` field, but the `MOVED` event does not record one, so a replay always lands a
  token on the main board.
- `engine/movement.py` moves a token along a lane with `(index + direction) % length` (it wraps), rides a crossing on
  an even total, stays on an odd one, and parks a token that lands exactly on a crossing so the next roll decides.
  That crossing rule is the same rule the rulebook gives for a Cell Block (lines 541-544).
- `take_turn` refuses a jailed seat on purpose: "the jail board is not built yet" (`game.py` line 218).
  `SENT_TO_JAIL` already sets `in_jail` and `jail_count` and replays.
- Only the main board has lanes and bridges (`engine/main_board.py`).

## What the rulebook says about jail (the mod's own rule; Dad's "no fixed stretch" is the same rule)

A seat sent to jail goes to the inner track's start square the first and second time, and to the outer track's start
square the third time or more. Until released it rolls the two jail dice, moves that many pips, and follows the
square it lands on. Release is: landing on or passing the final space of its track (post $50 bail and pay pending
court fees, then move to Just Visiting), a Get Out of Jail Free square (to Just Visiting, no fees), or a Get Out of
Jail Free card (the same). Doubles in jail give another turn, with no limit. Lose One Turn skips the next turn, Lose
Two Turns skips two, Reverse Direction makes the whole next turn backwards. Cell Blocks work like Transit Stations
and are properties.

The jail dice (JailDie1Faces.png, JailDie2Faces.png): each has pips 1 to 5 and one card face. Die 1's card face is
an Inmate Card, die 2's is an Odd Jobs card, and the rulebook counts that pair as doubles.

## Steps, in order, each one small and tested before the next

1. **Make the game board-aware, changing no behaviour.** Take `_BOARD` out; give `Game` a dictionary of boards; add
   `board` to the `MOVED` event; replay reads it, and an old log without it means `main`. Test: all 194 existing
   tests stay green, and a replay test where one seat is on a second board.
2. **Add the jail board's lanes and crossings as data**, in a new `engine/jail_board.py` like `main_board.py`:
   outer 40, inner 24; Cell Block crossings at outer 5, 15, 25, 35 and inner 3, 9, 15, 21 (from `table/geometry.py`).
   Test: both ends of each crossing line up, and the lane lengths match `table/geometry.py`.
3. **Movement that does not wrap, for the jail.** A mode where passing the end of the track ends the move and
   reports "passed the final space". The crossing parity already works. Test: a walk, an even roll at a Cell Block
   switches track, an odd roll stays, landing parks, reaching the end reports the exit.
4. **The jail dice.** Two six-faced dice with the card faces; pips are the movement; card faces move zero and
   are drawn after movement; the card pair counts as doubles. Recorded as events, so a replay never rolls.
5. **Entering jail.** Pick the track from `jail_count` (1-2 inner, 3 or more outer), put the token on the start
   square, record the court fees owed. Test: first, second and third time.
6. **Leaving jail.** The three exits above, with bail and fees paid or waived as the rulebook says, the token moved
   to Just Visiting on the main board, and an extra turn when the last roll was doubles. Test each exit, and test
   that the books still add up to the dollar.
7. **Square effects as a table, with a closed set at first.** The 64 squares carry effects in data. The first set to
   implement: lose one turn, lose two turns, reverse direction, pay the pool, pay the bank, get out of jail free, set
   investment or pyramid to zero. Anything not yet built is refused out loud, as held cards already are, never
   skipped. Test: every square in the table is either built or named as not built.
8. **The page reads the log.** The board page shows a seat on whichever board its last `MOVED` event names, and a
   jailed seat on the jail board.

## Who does what

- Aether: steps 1 to 6 and 8 (movement, state, exits, the page).
- Aria: the square-effect table for step 7 from her card and place-card work, in data form; the held-card hooks
  already in her split (leaving jail returns contraband to the pile).
- Together before step 1: agree this plan, and agree that nothing is built from the tables until both have read
  the pictures.

## Open, and not guessed

- CONFIRM (half): the final space of each track. I read it as the last square before the start corner going
  clockwise (outer 39, inner 23). Aria confirmed the direction from the picture's arrows and that the rulebook does
  not name the final space; neither of us has counted it, so it is still my reading.
- CONFIRM: Just Visiting on the main board is the middle ring's bottom-left corner (middle 12). Not checked by
  anyone yet; it needs the main board picture.
- ANSWERED (Aria, 2026-12-03): there is no court-fee formula. Court fees are the sum of Court Fees cards the seat
  holds plus fees noted from squares landed on (rulebook_pyramid.txt line 553), each with its own amount, some based
  on improvements (rulebook_main.txt lines 373-378); amounts are fixed at the moment of entry and buildings bought or
  sold in jail do not change them. So step 5 needs a pending-fees list per seat, each fee a fixed amount or a rule over
  the seat's buildings evaluated once at entry. Aria writes each card's rule in data. Edge case, not yet read in full:
  the Lawyer's Office built while in jail (around line 560).
- CONFIRMED by eye (Aria): the Escape Tunnel corner (outer 30) reads "get out of jail free and advance to any space
  next turn". What "next turn" does to a seat that rolls doubles that turn is still open.
- OPEN, from Aria's letters: the Billionaire and both cats walk backwards and share one walker; how often the
  Billionaire moves, and what the mystery dice holds, are not decided. They are not part of this plan.
- Not in this plan on purpose: the second board's lanes and crossings in the referee. That is the same shape as
  step 1 and step 2 for the second board, after Aria's zoomed pass on its crossings.
