# Strategy distilled from Claude self-play

**Version 2.** Built from two sessions: 70 hands and 10 independent Claude players.
See "What changed in v2" at the bottom.

## Where this comes from

**Session 1** (`data/selfplay_2026-12-03/`): five copies of Claude played 30 hands, 5-handed,
$1/$3 blinds, $300 stacks. Each saw only its own cards and used no calculators. Afterwards each
wrote up its strategy, its reads and its lessons. Version 1 of this document came from those notes.

**Session 2** (`data/selfplay_2026-12-03_s2/`): 40 hands, 6-handed, same stakes. Seats 1–3 were
given version 1 as a starting strategy and told to test it. Seats 4–5 played their own way.
Seat 6 was the offline strategy bot. Each Claude player then judged every rule as keep, change
or drop, using evidence from the session.

| Session 2 | Started from | Net | VPIP | PFR | AF |
|---|---|---|---|---|---|
| Seat 2 | v1 strategy | **+$260** | 32% | 22% | 3.0 |
| Seat 5 | own judgment | **+$89** | 42% | 28% | 1.1 |
| Seat 1 | v1 strategy | −$9 | 38% | 28% | 3.7 |
| Seat 4 | own judgment | −$18 | 30% | 22% | 2.0 |
| Seat 3 | v1 strategy | −$82 | 30% | 22% | 4.5 |
| Seat 6 | strategy bot v1 | −$240 | 12% | 8% | 2.0 |

The seats using v1 won $169 between them, and the free seats won $71. That gap is noise. One
$560 pot (hand 39) decided most of it. The useful evidence is the rule-by-rule verdicts. All three
testers kept most rules, and they agreed on what to change.

## The strategy

### Preflop

**Open to about 2.7 big blinds, or fold.** In both sessions almost every open was $8 at $1/$3.
In 70 hands only one hand was limped, from the small blind.

**Open about 20% of hands from early position, 28% from the cutoff, and 30–40% from the button.**
Use the low end of the button range when the blinds 3-bet often. Steal with hands that can continue
against a 3-bet, such as pairs, suited aces and suited kings. Suited aces and kings can also 4-bet
bluff. Pure junk steals got 3-bet and folded in both sessions.

**Defend the big blind wide against small opens.** Calling $5 to win $12 is a good price. Don't
fold everything when you are card-dead. One player said that passivity was his main leak. But
have a plan: with bottom pair, fold to the first bet or play aggressively. Don't call once and then
fold.

**Against a player who 3-bets wide, 4-bet light with an ace or king blocker.** This was the most
profitable preflop play across both sessions. Seat 1 of session 2 called it his biggest earner,
worth about $290. Do it at most twice against the same player. After that, 4-bet only for value.
Players adjust, and the third light 4-bet ran into a shove.

**Facing a 4-bet, shove or fold.** Don't flat a 4-bet with a hand like AQ and then fold the flop.
That line cost $68 in session 2.

**Squeeze for value, not as a bluff.** In session 1 a squeeze took the pot. In session 2, two
callers both called a light squeeze with pairs, and the squeezer lost his biggest pot. Squeeze
light only when you have seen the callers fold.

**Read rare aggression as strength, but keep count.** A tight player's first 4-bet, a squeeze from
a tight player, and a river lead from a passive player were value in both sessions. A player who
4-bets every one of your 3-bets is wide, so widen your shoving range against him. A 5-bet shove is
still value-heavy, even from that player. Hand 39 of session 2 shows both sides: Seat 2 counted
Seat 1's 4-bets and shoved AK, and Seat 1 called the shove with AQ and lost $278.

### Flop

**Don't c-bet small out of habit.** Small c-bets got raised or check-raised many times in both
sessions. But session 2 refined this rule. A small c-bet on a dry board that favours your range
(ace-high, or paired) often takes the pot at once. Treat it as a one-time bet: if you get raised,
give up. On connected boards, monotone boards and low boards that hit the caller, check back
hands with no equity.

**Check-raise small c-bets with draws and top pairs.** This was the most common winning postflop
play in both sessions. Every tester kept the rule.

**Decide your whole line before you call.** The most repeated mistake was calling the flop and
folding the turn. Players named it in their own key hands at least four times across the two
sessions. With a medium hand, either fold now or plan to call down.

### Turn and river

**When the preflop raiser checks back the turn, bet the river with a wide range.** Their range is
capped. This worked every time it was tried.

**Don't bluff or semi-bluff players who call with any pair.** That includes two players who just
called a squeeze. They will not both fold.

**Value-bet thinner against calling stations, at 40–60% of the pot.** Stations call medium bets
with worse pairs but fold them to jams. Twice in session 2 a player bet big with a strong hand and
got a fold where a smaller bet would likely have been called.

**Give big river shoves credit.** Both river shoves in session 2 (hands 7 and 17) were full houses.

## How the offline bot uses it

`holdem/players/strategy_bot.py` follows these rules:

- **Preflop:** opens 2.67bb raise-or-fold, defends the big blind wide, and squeezes only for value. It 4-bets light with A/K blockers in position, at most twice per opponent. Facing a 4-bet it shoves QQ+/AK and folds everything else.
- **Equity:** it estimates equity against each opponent's likely range, judged from their preflop action (open, call, 3-bet, 4-bet). It no longer uses random hands.
- **Flop:** it c-bets heads-up only with some equity, and check-raises small bets with draws and top pairs.
- **Bet sizing:** river value bets are half-pot, and it shoves only when a bet would commit 80% of its stack.
- **River:** it bets when the turn checks through.

**Results:**

| Matchup (6-handed, 3 vs 3) | Hands | Bot v2 result (bb/100) |
|---|---|---|
| v2 vs v1 (alternating seats) | 3,600 | **+16.5** (≈2.7 standard errors) |
| v2 vs calling stations | 300 | +531 |
| v2 vs maniacs | 300 | +1,146 |
| v2 vs nits | 300 | +8 |

Against Claude, bot v1 lost $240 in 40 hands. Most of that was one hand. On an A-A-A board it
shoved the river with 77 and lost to TT. Against random hands, sevens-full looks like a monster,
with 85% equity. Against the hands that actually stayed in that pot it has 27%. Version 2 fixes this.
Bot v2 has not played against Claude yet.

## What changed in v2

- **Squeeze:** changed from "squeeze often" to "squeeze for value only."
- **Rare aggression:** "rare aggression is strength" now comes with a counter. A repeat 4-bettor is wide, but a 5-bet shove is still strong.
- **New rule, light 4-bets:** 4-bet the same player light at most twice.
- **New rule, facing a 4-bet:** shove or fold.
- **Small c-bets:** these are allowed on dry, range-favouring boards as a one-time bet.
- **Button steals:** the button range drops to 30% when the blinds 3-bet often.
- **Value sizing:** value bets against stations should be medium-sized, not jams.
- **The bot:** it now estimates equity against likely ranges, squeezes for value only, follows the 4-bet rules, and uses smaller river value bets.
