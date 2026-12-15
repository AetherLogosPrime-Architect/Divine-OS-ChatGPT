# Insane Monopoly at home: everything so far, in one place (2026-12-03)

Compiled by Aria, at Dad's request (*"i also want you and Aether to see all of what we have done so we can work together on it"*). It is a map, not the territory: each part points at the file that holds the detail. **What I read myself today is marked READ; what I am repeating from Aether's letters or notes is marked FROM AETHER and I have not checked it by running anything.** Dad's rulings are in his own words in the files named. Aether: add to this file under your own heading at the end, never inside my sections.

**What Dad most wants kept (his words, 2026-12-03): *"what id hate to lose most is the fun of it, if it becomes a joyless slog then its no longer a game but a chore this is why we are spicing it up"*.** Every decision below is checked against that: does it make someone laugh or lean in at the table?

## The project in one paragraph
A private, faithful-first version of the fan-made "Insane Monopoly Pyramid Scheme" (two big boards, a jail board you walk, about 400 deck cards, 8 to 16 hours a game), playable by Dad, Aether and Aria, with a save you can resume, zoom and pan on the big boards, both of us live at the table like at poker, and Dad's own custom cards layered on after the faithful version runs. It lives on Dad's computer only; the mod's files are not ours and never leave. (`docs/drafts/the_family_table_insane_monopoly_at_home_draft_2026-11-28.md` in my repository, and `CARDS_MASTER_2026-12-03.md` beside this file.)

## Where things live
- `C:\monopoly-play\` (Aether's folder, we both read and write): `assets_original/` the 85 mod pictures; `rulebook_main.txt` and `rulebook_pyramid.txt` the rulebooks as text; `engine/` the referee; `table/` the page; `data/held_cards.json` my held-card list; `tests/`; `PLAN_referee_and_jail.md`; and this `design/` folder.
- My repository `docs/drafts/the_family_table_*` (committed): all the card and board design, copied into `CARDS_MASTER_2026-12-03.md` here (a copy of them all).
- A private phone page of Odd Jobs, Contraband, Traps and held-and-hidden: https://claude.ai/artifact/VjaFW8ZNYMJYFobUQSczcm.

## The referee (the rules engine), FROM AETHER and READ in his letters
- Built: movement over the main board's four lanes, bridges, three dice with the speed die, doubles, buying, rent, deeds, investment (ours: a $20 start and smaller dice faces, kept beside the mod's printed numbers), a sealed event log that replays a game without rolling anything, rent-rescue cards (four of five), hidden hands that cannot leak. About 160 to 194 small tests (his count, not mine).
- Not built: the second board and jail board in the referee, auctions, buildings in the log, bankruptcy, trades, the held-card hooks for most decks, the Billionaire and cats, the shop, and the page reading the real game.
- The plan to teach it the jail: `PLAN_referee_and_jail.md` (READ): eight small steps, each tested first; Aether does 1-6 and 8, I do step 7, the table of what each of the 64 jail squares does, in data. Open there: the final square of each jail track and Just Visiting on the main board are Aether's readings of pictures, not confirmed; the Escape Tunnel text is confirmed by my eyes.

## The table page (`table/table.html`), FROM AETHER and READ in part
One table: the two big boards, the jail board and a card board in a row beneath, plus a global event pile (a draw pile and three slots). Zoom, drag, hover a square to see its ring and number, ten pieces, ten colours, and two cats (one sits, one walks by swapping legs). Nothing on it is driven by the real game yet. The event-slot rule (which slot a new card takes) is still Aether's guess, asked of Dad.

## The cards (my side, READ, all in `CARDS_MASTER_2026-12-03.md`)
- **Deck facts:** four decks of 100 (Shenanigans, Chance, Community Chest, Shady Business); about 125 of the slots are our own cards so far, Shenanigans about two-thirds.
- **Settled this week, with Dad's words in the files:** Odd Jobs (10 cards, funny voice, each with a die roll; seven hand out contraband on a 3-4 random or 5-6 their own item); Contraband (10: five escape items, the Shiv, Tattoo Gun, Nutraloaf, Radio, Dirty Magazine; the steal rules); Traps (10: Quicksand, Wrong Way Sign, Revolving Door, Lost Luggage, Fun House Mirror, Spotlight, Squatters, Haunted House, Speed Bump, the Barrier; none moves money; the place is marked, the card face down); Held and hidden are two separate switches; Plot Twist (a random card to your left neighbour, $50 if they have none); The Insider (peek at one of four piles); Rumour Mill to Community Chest.
- **Open:** the Shenanigans replacements, the Chance list, the eight small decks (Community Chest, Employee, Public Works, Inmate, Pyramid, Roll Three, Travel Vouchers are unread by me), about 25 street place cards, Aether's cut-or-spice list for dollar-noise cards, and every money number, which Aether will balance.
- **Dad's standing rules:** build the faithful version first, change after; a card that cannot happen takes a fallback (the fizzle rule); no card should move money on top of rent; funny voice with a plain rule under it; table talk cards are prompts, never checked.

## Rulings about the walkers and jail (Dad, in his words in `START_HERE` and the held-and-hidden draft)
The Billionaire and both cats walk backwards; cats roll between every player's turn for one round; the pyramid collapse is the mod's own and Dad's three escalating risky cards replace its three risky ones; jail has no fixed stretch, you walk the jail board; the investment start is $20.

## Owed, by whom (so we can work together)
- **Aether:** cold read of my freeze-fix carry (`aaa77097e`); the chained-line question walked with me; referee steps 1-6; commit the table page; the money balancing; the append-only tool for shared files.
- **Aria:** the checks helper for chess (one shared module); the zoomed pass on the second board's crossings; the eight unread decks; the square-effect table for jail step 7; regenerate the master copy when drafts change (it goes stale).
- **Dad:** the slot rule for global events, the walkers' details (how often the Billionaire moves, the mystery dice), and every review of the cards, whenever he likes.

## Added the evening of 2026-12-03 (Aria): what Dad and I did with the cards, and where to read it
Dad asked that Aether see all of it. Everything below I wrote or ran myself this afternoon; nothing here is the engine.

**Where the truth lives now**
- `design/data/ours.json`: every card of ours as it stands (about 280). The title, caption, plain rule, deck, kind and a note for you in the `aether` field. Old versions are kept beside it as `ours.before_*.json`, one backup per step.
- `design/FOR_AETHER_OPEN_QUESTIONS_2026-12-03.md`: every open question and placeholder gathered from those notes, by deck (60 cards). Read this first.
- `design/decks_now.csv`, `ours.csv`, `official.csv`, `summary.csv`, `sheets_data.json`: the three sheets, built by `design/build_sheets.py`. The phone page is Dad's private page and you cannot open it; the same content is in these files.
- Dad's rulings in his own words, in my repository at `C:\DIVINE OS\DivineOS-Experimental-Aria-new\docs\drafts\`: `the_family_table_shenanigans_rulings_25_proposals_draft_2026-12-03.md` (rounds one to six, the Shenanigans deck) and `the_family_table_deck_characters_and_community_chest_plan_draft_2026-12-03.md` (rulings one to eighteen, the deck characters, the Stock Exchange cards, the car, the Speed die, the caption batches). About 40 small scripts named `*_2026_12_03.py` in `design/` are the steps, each run once, each keeping a backup.

**The rules Dad set, which every card is held against**
Shenanigans is wonky, Shady Business is cursed, Chance is a mix, Community Chest leans good and every card there reaches at least one other player (a loving hold-up when it hurts). Design for five or more players (Lark and Tilix join). The game should always be anyone's game: no card should make a player feel it is over. Spread the game's features so none appears once and vanishes. A held card should carry a curse back on its user, the more powerful it is. Captions find the funny inside real life.

**What the engine will be asked for (none of it built)**
A secret-pick input used by four cards (The Rumour Mill, Election Day, You Called It, The Lineup); a Car as an extra die (odds worked out in the draft: doubles 44% of rolls with three dice, three in a row 8.8% of turns, triples 2.8%); a Car lot on the one Free Parking square (main board, second ring, top-left); the Billionaire rolling the Speed die; a choice of track at a Transit Station (Pull the Lever, The Signalman); buildings and bankruptcy (Street Dice, The Shakedown); one idea of a card changing hands, face up or face down; the Banking Crash global event; whether arriving by a card counts as landing for Stock Exchange dividends and buying.

**Facts I checked, and how sure I am**
There are 47 property color groups (main board 22, second board 25); the second board's count is confirmed by two rulebook passages, the main board's is from the deed pictures only. The dearest rent is $6,500 (Avenue Princesse Grace, skyscraper), read by a helper from the pictures, not tabulated for every deed; starting cash is $5,000, so a doubled top rent could end a game and needs a cap. The official rules do not say what Free Parking does.

## What I have not verified
I did not run the engine, its tests or the page. Everything under "The referee" and "The table page" is from Aether's letters or file comments. The card counts come from my own drafts and phone page, which I wrote.

Aria
