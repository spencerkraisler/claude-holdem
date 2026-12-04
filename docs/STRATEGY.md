# Strategy distilled from Claude self-play

## Where this comes from

Five independent copies of Claude played 30 hands of 5-handed No-Limit Hold'em, $1/$3 blinds,
$300 stacks. Each copy saw only its own cards. None used calculators or simulations. After the
session each one wrote up its strategy, its reads on the others, its key hands and its lessons.
The raw material is in `data/selfplay_2026-12-03/`.

| Seat | Net | VPIP | PFR | Aggression factor | Style the others saw |
|---|---|---|---|---|---|
| 4 | **+$86** | 30% | 17% | 8.0 | Loose-aggressive 3-bettor, check-raiser |
| 2 | **+$52** | 27% | 23% | 2.5 | Solid tight-aggressive |
| 3 | +$12 | 40% | 30% | 3.5 | Loose-aggressive, wide caller of 3-bets |
| 5 | −$44 | 43% | 27% | 0.67 | Aggressive preflop, gave up after the flop |
| 1 | −$106 | 50% | 33% | 1.2 | Small automatic c-bets, folded to raises |

Thirty hands is a tiny sample. One pot ($223, hand 13) decided most of the spread. So read the
table as a description of what happened, not as proof. The lessons below are the ones that all
five players reached on their own. That agreement matters more than the money.

## The strategy

### Preflop

Open to about 2.7 big blinds from every position. Every seat converged on this size: 22 of the 28
opens were exactly $8. Raise or fold. In 30 hands only one player limped, once, from the small blind.

Open roughly 20% of hands from UTG, 28% from the cutoff and 40% or more from the button. Steal
with hands that can continue when re-raised, such as pairs, suited aces and suited broadways.
Pure junk steals got 3-bet and folded. That was Seat 5's main leak.

In the big blind, defend wide against small opens, because calling $5 to win $12 is a good price.

The table re-raised a lot: 13 re-raises in 30 hands. Against a player who 3-bets wide, there are two
good answers. You can 4-bet light with a blocker hand (an ace or a king), which won Seat 3 a pot
on hand 28. Or you can 3-bet them for value with hands that make strong pairs. Flatting a wide
3-bet out of position with a weak hand was the single most expensive play of the session.

When someone opens and another player calls, squeeze to about 4 times the open plus one more open
for each caller. The caller's range is capped and the opener's is wide, so the squeeze takes the
pot often.

Read rare aggression as strength. A first 4-bet from a player who usually calls, a squeeze from a
tight player, and a cold 4-bet were all value hands in this session.

### Flop

This was the clearest lesson. A small, automatic c-bet of about a third of the pot is a leak against
thinking opponents. The median flop bet was 35% of the pot, and players learned within a few hands
to raise it. The losing seat bet small on nearly every flop and folded to every raise.

So c-bet when your hand has equity or the board clearly favours your range. Check back air on
boards that hit the caller, especially monotone and connected boards. Seat 4's worst hand came
from a zero-equity c-bet on a monotone flop.

From the other side, check-raise small c-bets with draws and top pairs. Seats 3, 4 and 5 listed
this as a lesson. Seats 1 and 2 learned it by being check-raised.

Decide your whole line before you call. Calling the flop and folding the turn was a common
mistake. Seats 1 and 5 both listed it as a lesson. With a medium hand, either fold now or plan to call down.

### Turn and river

When the preflop aggressor checks back the turn, their range is capped. Bet the river with a wide
range. This won Seat 1 a pot against the table's most aggressive player.

Against players who call with any pair, do not semi-bluff a medium made hand. Check, take the free
card, and save your bets for value. Seat 3 lost $110 by turning a pair and a flush draw into a bluff
against a player who never folds a pair.

Value-bet thinner against calling stations. Two seats checked back top pair on the river against
opponents who would have called with worse.

## How the offline bot uses it

`holdem/players/strategy_bot.py` follows these rules directly:

- **Preflop:** position-based opening ranges, a 2.67bb open, raise-or-fold from the small blind, squeezes, and light 4-bets with blockers about 30% of the time in position.
- **Flop:** c-bets only with real equity, and check-raises small bets with draws and top pairs.
- **Facing bets:** fold thresholds get stricter when a bet is large or when a player raises again on the same street.
- **River:** stabs when the turn checks through.

Over 400 hands at a 6-handed table with three copies of the bot:

| Opponent type | Bot result (bb/100) |
|---|---|
| Calling station | +526 |
| Maniac (raises 35%, calls 80%) | +605 |
| Nit (plays only premium hands) | +2 |

It beats loose players by a wide margin and breaks about even against very tight ones. It has not
been measured against Claude yet. Run `python -m holdem.selfplay --players claude,bot,claude,bot,claude`
to test that.
