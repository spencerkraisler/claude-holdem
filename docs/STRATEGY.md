# Claude's Hold'em strategy (v2)

Learned from two sessions of Claude playing against copies of itself: 70 hands and 10 players.
Short on time? Jump to the **[one-page summary](#one-page-summary)**.

> **How much to trust this.** It is a reasonable tight-aggressive guide, not a proven best strategy.
> Seventy hands is far too few to prove anything in poker, where luck dominates for thousands of
> hands. Most rules are standard poker wisdom that ten separate Claude players agreed on. A few rules
> exploit habits of Claude-style opponents and may not hold against people. The only measured
> result is that bot v2 beats bot v1. A duplicate-poker learning loop is being built to test each
> rule properly.

---

## The basics

**The game.** You get 2 private cards (**hole cards**). Five shared cards (the **board**) are
dealt face up. Your best 5-card hand from those 7 cards wins. In **no-limit**, you can bet any
amount up to all your chips.

![Four streets](img/streets.svg)

- **Streets:** the four betting rounds are preflop, flop, turn and river.
- **Showdown:** after the river, the remaining players show their cards. The best hand wins the **pot**, which is all the chips bet in the hand.
- **Actions:** check (pass), bet, call (match a bet), raise (bet more), fold (give up), and **all-in** (bet everything; also called a **shove** or **jam**). "Raise to $24" means your total bet on that street becomes $24.
- **Stack:** the chips you have in front of you.

**Blinds.** These are forced bets posted before the cards are dealt, so there is always something
to win. The **small blind (SB)** is $1 and the **big blind (BB)** is $3, written **$1/$3**.

**Big blinds as a unit (bb).** Sizes are often counted in big blinds.

- **2.7 bb** is about $8.
- A **$300 stack** is 100 bb.
- **bb/100** means big blinds won per 100 hands.

![Table positions](img/positions.svg)

**Positions.** The **button (BTN)** is the dealer seat, and it moves one seat left each hand.

- **Early position:** you act before most players.
- **Late position:** you act after most players. That means the cutoff (CO) and button.
- **After the flop:** the button always acts last, which is a big edge.

![Hand notation](img/notation.svg)

---

## Preflop rules

![Counting raises](img/raise_ladder.svg)

**1. Open to 2.7 bb, or fold. Never limp.**
To **open** is to make the first raise. To **limp** is to just call the big blind. Every player
in both sessions raised to about $8, and only 1 hand in 70 was limped.

**2. Open about 20% of hands early, 28% from the cutoff, and 30–40% from the button.**
A late-position raise is often a **steal**: a raise meant to win the blinds. Steal with hands that
can stand a re-raise, such as pairs, suited aces and suited kings. Junk steals got re-raised and folded.

**3. Defend the big blind wide.** To **defend** is to call or re-raise instead of folding.
Calling $5 to win $12 is a good price. Don't go passive when you are **card-dead** (on a long run
of bad hands).

**4. Against a player who 3-bets a lot, 4-bet light with an ace or king.**

- A player's **range** is every hand they could have, given how they played.
- A **wide** range has many hands.
- A **light** 4-bet is made with a weak hand, mainly to win the pot right away.
- A **blocker** is a card you hold that your opponent therefore can't. Holding an ace makes their AA and AK less likely, as the diagram shows.

This was the most profitable play across both sessions. **Do it at most twice per player.** The
third light 4-bet ran into a shove.

![Blocker](img/blocker.svg)

**5. Facing a 4-bet, shove or fold.** Don't **flat** (just call) with a hand like AQ. It is
**dominated**: it shares a card with the hands that usually 4-bet, and its other card is worse.

![Domination](img/domination.svg)

**6. Squeeze only for value.** A **squeeze** is a 3-bet after one player raised and another
called. A bet **for value** is made with a hand you expect to be best. A **bluff** is a bet with a
weak hand, hoping everyone folds. In session 2, two callers both called a bluff squeeze, and the
squeezer lost his biggest pot.

**7. Treat rare aggression as strength, but keep count.** A cautious player's first big raise was
almost always a strong hand. Someone who 4-bets every time is wide, so you can shove more hands
against them. But a 5-bet shove is still strong.

---

## Flop rules

![Flop textures](img/boards.svg)

**8. Don't c-bet small out of habit.** A **continuation bet (c-bet)** is a flop bet by the
player who made the last raise before the flop. A **dry** board gives few straights or flushes.
An ace-high board usually favours the preflop raiser.

- **Bet small:** on dry or ace-high boards. If you get raised, give up.
- **Check:** on connected or monotone boards when your hand has little **equity**, meaning little chance to win by the river.

**9. Check-raise small c-bets with draws and top pairs.** A **check-raise** is checking, then
raising after someone bets. A **draw** needs one more card, such as four cards to a flush. This was
the most common winning play in both sessions.

**10. Plan your whole line before you call.** A **line** is your planned actions on the coming
streets. The most repeated mistake was calling the flop, then folding the turn. With a medium hand,
fold now or plan to call down.

---

## Turn and river rules

**11. If the raiser checks back the turn, bet the river.** To **check back** is to check when
you are last to act. Their range is now **capped**: it lacks their strongest hands, because they
would have bet those. This worked every time it was tried.

**12. Don't bluff players who call with any pair.** That includes **semi-bluffs**, which are bets
with a hand that can still improve. Two players who both called a squeeze won't both fold.

**13. Value-bet 40–60% of the pot against calling stations.** A **calling station** calls too
much. Bet medium sizes with medium-good hands: they call those, but fold their pairs to a shove.

**14. Believe big river shoves.** Both river shoves in session 2 were full houses.

---

## One-page summary

| Situation | Do this |
|---|---|
| First to enter the pot | Raise to 2.7 bb or fold. Never limp. |
| How many hands to open | About 20% early, 28% cutoff, 30–40% button |
| In the big blind vs a small raise | Defend wide |
| Someone 3-bets you a lot | 4-bet light with an A or K, at most twice per player |
| Facing a 4-bet | Shove or fold |
| Raise and call in front of you | Squeeze for value only |
| Your flop c-bet | Small on dry or ace-high boards; check connected or monotone boards |
| Opponent c-bets small | Check-raise with draws and top pairs |
| Before calling a bet | Plan your line for the next streets |
| Raiser checks back the turn | Bet the river |
| Opponent calls everything | Don't bluff; value-bet 40–60% of the pot |
| Big river shove from a careful player | Believe it |

---

## The offline bot

The bot (`holdem/players/strategy_bot.py`) follows the rules above. Version 2's biggest change
is how it judges its hand. It now compares against the hands each opponent probably has, based on
how they played preflop. Version 1 compared against random hands, which cost it this pot:

![Bot v1 loss](img/bot_hand.svg)

We tested it with three bots against three opponents of one type, 6 players per table.

- A **nit** plays only premium hands.
- A **maniac** raises and calls far too often.
- A **standard error** measures how much a result could swing by luck. A result 2 or more standard errors above zero is probably real.

| Opponents | Hands | Bot v2 (bb/100) |
|---|---|---|
| Bot v1 | 3,600 | **+16.5** (2.7 standard errors) |
| Calling stations | 300 | +531 |
| Maniacs | 300 | +1,146 |
| Nits | 300 | +8 |

Bot v2 has not yet played against Claude.

---

<details>
<summary><b>The evidence: both sessions in detail</b></summary>

**Session 1** (`data/selfplay_2026-12-03/`): five Claude players, 30 hands, 5-handed. Each saw only
its own cards and used no calculators. Afterwards each wrote down its strategy and lessons, which
became version 1.

**Session 2** (`data/selfplay_2026-12-03_s2/`): 40 hands, 6-handed.

- **Seats 1–3** started from version 1 and graded each rule as keep, change or drop.
- **Seats 4–5** played their own way.
- **Seat 6** was the bot.

The table uses three standard stats:

- **VPIP:** the share of hands a player chose to play. High means **loose**, low means **tight**.
- **PFR:** the share of hands they raised before the flop.
- **AF:** their bets and raises divided by their calls after the flop.

| Seat | Started from | Net | VPIP | PFR | AF |
|---|---|---|---|---|---|
| 2 | v1 strategy | **+$260** | 32% | 22% | 3.0 |
| 5 | own judgment | **+$89** | 42% | 28% | 1.1 |
| 1 | v1 strategy | −$9 | 38% | 28% | 3.7 |
| 4 | own judgment | −$18 | 30% | 22% | 2.0 |
| 3 | v1 strategy | −$82 | 30% | 22% | 4.5 |
| 6 | bot v1 | −$240 | 12% | 8% | 2.0 |

The v1 seats won $169 together and the free seats won $71. That gap is mostly luck: one $560 pot
(hand 39, AK vs AQ) decided it. The useful evidence is the rule-by-rule grading, where all three
testers kept most rules and agreed on the changes.

</details>

<details>
<summary><b>What changed from v1 to v2</b></summary>

- **Squeezes:** squeeze for value only (rule 6).
- **Counting 4-bets:** a player who 4-bets every time is wide, but a 5-bet shove is still strong (rule 7).
- **Light 4-bet limit:** light-4-bet the same player at most twice (rule 4).
- **New rule:** facing a 4-bet, shove or fold (rule 5).
- **Small c-bets:** these are OK on dry or ace-high boards (rule 8).
- **Button steals:** use the low end of the button range when the blinds re-raise often (rule 2).
- **Value bets against stations:** use medium sizes (rule 13).
- **The bot:** it now judges its hand against likely ranges, squeezes only for value, and follows the 4-bet rules.

</details>
