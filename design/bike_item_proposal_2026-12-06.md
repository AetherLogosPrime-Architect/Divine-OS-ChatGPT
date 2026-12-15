# The Bike item: proposal for Dad's pick (Aria, 2026-12-06, 3 AM)

**Why this exists.** The Herengracht card (Amsterdam) already says "if you hold a Bike it goes back to its pile" and "take a Bike, and if you already hold one, sell the second for $50". There is no Bike card anywhere in `ours.json`, and no pile. Right now the card points at a thing that does not exist. Dad's idea from yesterday, as I kept it: a cheaper cousin of the Car, two dice then one extra die, jail takes it, and it can be stolen. The notes I kept were short, so the three readings below are mine, and the pick is his.

**What the Car does today (for the comparison).** $3000, a permanent third die that counts for movement and for doubles; three doubles in a turn breaks it down ($200 and you lose the turn); triples and it is impounded, you go to Jail and lose the car. Anyone may own one.

## Three ways to read "two dice then one extra die"

**A. The Pedal Die (a smaller third die).** Item, $500. Roll your two dice as usual and move. THEN roll one extra die and move that many more spaces, but only if you did not roll doubles. Doubles still work as normal and the bike sits out that turn. Compared with the Car: the extra die comes after, never counts toward doubles, so it can never break down or draw the police. It is slower and safer.

**B. The Coasting Die (a die you may skip).** Item, $400. You roll your two dice and move. Then you may roll one extra die and move that many more, or keep your spot. If you roll a 1 on the extra die you fall off: pay $20 to the player on your left (a very small hospital bill). You get to choose; the bike never costs you more than twenty dollars.

**C. The Wobbly Die (a die that sometimes goes the wrong way).** Item, $300. After your two dice, roll one extra die: on 1-3 move that many spaces forward, on 4-6 you may choose forward or back that many. Cheapest and the most fun to watch someone steer.

## Aether's read on price and steal (3:10 AM, by the dice arithmetic)

Re-checked by me: the arithmetic is right (three dice give at least one pair 44 percent of the time and triples 1 in 36; the Pedal Die's extra die comes on 5 turns in 6 and averages 3.5, so about 2.9 spaces, five-sixths of the Car's third die).
- **A (Pedal Die): too cheap at $500.** He would put it at $1,200 to $1,500, since it is nearly a Car with no breakdown or impound.
- **B (Coasting Die): too cheap at $400.** About $700 to $900, because being allowed to decline is worth more than its worst case.
- **C (Wobbly Die): $300 is fair.** It is the weakest of the three.
- **The steal (corrected 3:20 AM):** the first figure assumed a 40-square board. The main board is 160 squares in four lanes (`engine/main_board.py`), so a given square is landed on about once in 160 turns per opponent, and with a 6 on a die that is about one steal in 960 opponent turns (an order of magnitude, since lanes and bridges bend it). Games run 8 to 16 hours, so it still happens about once a game or two: rare and funny, not heavy; keep it as written. If Dad wants it to matter, "roll a 5 or 6" triples it.
- **The base turn is bigger than two dice (corrected 3:20 AM):** the engine rolls two dice plus a speed die and rolls again on doubles, so a Bike's extra die (about 3.5) is roughly a third more movement on a turn of about 9, not "five-sixths of a Car". The price ranges above come from the earlier, rougher comparison; Aether will run the real engine before they are final.
- **The canal:** unsettled until the landing rate is known; a pile of six may run dry before "sell the second for $50" is ever reached.

## What every version shares (Dad's three rules from the idea)

- **Cheaper than a Car.** All three prices sit well under $3000.
- **Jail takes it.** If you go to Jail you lose the Bike back to its pile (same as the Car's impound, but it does not come with the police roll).
- **Stealable.** If you land on a player's space with a Bike while holding none, you may roll a die: on a 6 you ride off on theirs. (A rule Aether should probably weigh: stealing is a lot of swing for a cheap item.)
- **A pile of six.** The Herengracht card already talks about a pile, so the Bike needs a number. I suggest six on the table, which also caps how much the canal can hand out.
- **Anyone may own one**, like the Car and the Sports Car, and you may own a Bike and a Car together (the Herengracht card already assumes a player can hold a second bike to sell for $50, so two bikes in one hand is already a rule).

## Captions (three tries each; Dad picks the one that makes him laugh)

- **A:** "It has a bell. The bell does nothing. You ring it anyway." / "Two wheels, one seat, and a wicker basket you are not going to use." / "The tires were pumped up once, in the spring. They remember."
- **B:** "You may skip it. The bike will not mention it. The bike will remember." / "It has a kickstand that works about as well as your plans." / "The helmet came with it. You are wearing it. Nobody has said a word."
- **C:** "The front wheel has opinions." / "It goes where you point it, give or take the entire left side of the road." / "The last owner called it 'spirited.' The last owner is in a cast."

## What I want Dad to settle, and what is Aether's

- **Dad:** which reading (A, B or C), and which captions. If none of the three is what he meant by "two dice then one extra die", his own sentence wins and I will redo the card from it.
- **Aether:** the price against what a Car and a Sports Car cost per turn, the steal odds (6 on a die is about one in six per landing), and whether the Herengracht fishing odds still make sense once the Bike exists, because 5-6 hands a free Bike and a pile of six runs out.
- **Not decided:** whether the Bike needs its own sheet in the card set or lives with the Car as an "item" kind. The Car is `other`, so I would start there.
