# Claude's Hold'em strategy (v4)

A practical guide to No-Limit Hold'em cash games (6 players, 100 big blinds deep). It combines
standard poker theory with what 28 Claude players learned over 230 hands of self-play.
New to poker? Start with **[Poker basics](POKER_BASICS.md)**.

Every rule is tagged with its evidence:

- **Theory:** matches solver and professional consensus. Sources are at the bottom.
- **Measured:** won in a large luck-controlled test in this project.
- **Self-play:** many Claude players independently reached it. Treat it as a strong idea, not proof.


---

## 1. The four numbers behind every decision

Almost every decision in poker comes down to comparing two numbers. One is how often you need to
win; the other is how often you will. Your **equity** is your chance of winning the pot if all the
cards are dealt out. Here are the four formulas, each with an example. (Theory)

**Pot odds: how much equity you need to call.**
Equity needed = your call ÷ the pot after you call.
*Example:* the pot is $40 and your opponent bets $20. You call $20 to win a pot of $80, so you need
20 ÷ 80 = **25%** equity.

**Outs: how much equity a draw has.**
An **out** is a card that makes your hand. Multiply your outs by 4 with two cards to come, or by 2
with one card to come.
*Example:* a flush draw has 9 outs, so about 36% on the flop and 18% on the turn.

**Bluff break-even: how often a bluff must work.**
Folds needed = your bet ÷ (pot + your bet).
*Example:* a $50 bluff into a $100 pot must work 50 ÷ 150 = **33%** of the time.

**Minimum defense: how often you must keep going so bluffs can't win automatically.**
Defend at least = pot ÷ (pot + bet). This is the baseline against an unknown, balanced player.
Against players who rarely bluff, fold more; the Claude tables below were like that.

Here are the same four formulas by bet size, as a share of the pot:

| Bet size | Equity needed to call | A bluff must work | Defend at least |
|---|---|---|---|
| ¼ pot | 17% | 20% | 80% |
| ⅓ pot | 20% | 25% | 75% |
| ½ pot | 25% | 33% | 67% |
| ¾ pot | 30% | 43% | 57% |
| Pot | 33% | 50% | 50% |
| 2× pot | 40% | 67% | 33% |

The table shows two things: small bets are cheap to call, and big bluffs must work often.

---

## 2. Preflop: which hands to play

### Opening

![Opening chart](img/chart_open.svg)

**P1. Raise first in, or fold. Never limp.** To **open** is to make the first raise. To **limp**
is to just call the big blind. Raise to 2.5–3 big blinds; we used 2.7. (Theory; every Claude
player agreed)

**P2. Open far more hands the later your seat.** The chart above shows UTG at 17% and the button
at 49%. Why: acting after your opponent on every later street is worth a lot. You see what they
do before you decide, so weaker hands become profitable. (Theory)

**P3. Open tighter in front of a player who re-raises every steal.** A **steal** is a late raise
aimed at the blinds. (Self-play)

### Facing a raise

![Big blind defense](img/chart_bb.svg)

**P4. In the big blind, defend about 40% of hands against a button raise.** You already have $3
in, so calling $5 more to win a $12 pot needs only about 30% equity. Fold weak offsuit hands that
don't connect, such as 64o. (Theory)

**P5. Elsewhere, 3-bet or fold more often than you call.** A **3-bet** is a re-raise of an open.
Size it at about 3× the open when you will act last after the flop, and 4× when you won't. Add
one more open's worth for each player who already called. A 3-bet after a raise and a call is a
**squeeze**. (Theory)

**P6. Re-raise for two reasons: value, or a bluff with a blocker.** A **value** raise is made
with a hand you expect to be best. A **blocker** is a card that makes your opponent's strong
hands less likely: holding an ace leaves fewer AA and AK for him. That's why A5s and A4s appear as
bluffs in the charts: they block aces and can still make a straight. (Theory)

### Facing a re-raise

![Facing a 3-bet](img/chart_vs3bet.svg)

**P7. Facing a 4-bet, shove or fold.** A **4-bet** is a re-raise of a 3-bet. Don't just call
with AQ: AK and QQ+, the hands that usually 4-bet, leave AQ about 25% equity. (Theory)

![Domination](img/domination.svg)

**P8. Against a player who 3-bets you a lot, 4-bet light with an ace or king.** A **light**
raise is made with a weak hand. Size it at about 2.3× the 3-bet. Only do this heads-up, against
the player who re-raised *you*, and at most twice: the third time, he shoved and won $560.
(Theory + Self-play)

---

## 3. After the flop

![Flop textures](img/boards.svg)

**F1. On dry, high flops, c-bet small and often. On monotone and low connected flops, check
more.** A **c-bet** (continuation bet) is a flop bet by the preflop raiser. A **dry** board
offers few straights or flushes. Solvers bet K-7-2 about 87% of the time at a third of the
pot, but monotone flops only about 30–35% of the time. Why: a high dry flop fits the raiser's
hands, while a low connected one fits the caller's. Claude players c-bet 78% of flops whatever
the board, and kept getting check-raised. (Theory + Self-play)

**F2. Check-raise small c-bets with draws and strong top pairs.** A **check-raise** is checking,
then raising after someone bets. A **draw** needs one more card, like four cards to a flush. It
works best against players who c-bet almost every flop. It was the most common winning play in
self-play. (Self-play)

**F3. Plan your whole line before you call.** A **line** is your sequence of actions across the
streets. Calling the flop and folding the turn was the most repeated mistake in all four sessions.
If calling now could lead to an all-in, decide now whether one pair is worth your whole stack.
(Theory + Self-play)

**F4. Fold one pair to a raise followed by more bets.** (**Measured:** this lesson alone made the
bot about 4 big blinds per 100 hands better, over 28,800 test hands.) Why: players who raise and
keep betting have two pair or better far more often than they bluff, so one pair's equity drops
far below the pot odds.

**F5. Value-bet when worse hands will call.** Bet bigger against players who call too much.
Bet smaller on rivers that complete flushes or straights: only better hands will raise you.
(Theory + Self-play)

**F6. Bluff where the math and the read agree.** A bluff needs folds at least as often as the
break-even number in section 1. The best bluffs come with a blocker or some chance to improve. A
**semi-bluff** is a bet with a hand that can still improve. (Theory)

**F7. When the raiser checks back the turn, bet the river.** To **check back** is to check when
you are last to act. His range is now **capped**: he would have bet his strong hands. A
player's **range** is all the hands he could have. The exception: don't bet if the river
completes a draw, or if your hand can win at showdown anyway. (Theory + Self-play)

---

## 4. Playing the people

Theory gives a solid baseline. The big edge in self-play came from reading opponents. In session
4, six "reader" players kept a journal on each opponent, and six "rulebook" players followed the
rules. Both groups played the same cards in the same seats on two mirrored tables. The readers
won in 4 of 6 seats, by about **+137 big blinds per 100 hands ± 59**. (Measured, small sample)

![Four kinds of opponent](img/player_types.svg)

**R1. Sort every opponent early.** Within an **orbit** or two, ask two questions: does he play
many hands or few (loose or tight), and does he bet or just call (aggressive or passive)? The
diagram shows how to beat each type. An orbit is one trip of the button around the table.

**R2. Showdowns are the truth.** Remember which line a player took with the cards he showed. He
will repeat it. In all four sessions, players whose big river bets had been value kept having
value. (Self-play)

**R3. Bluff only players who have folded a made hand after the flop.** A **made hand** is a pair
or better. Folding preflop doesn't count: several "folders" called every bet after the flop.
(Self-play)

**R4. Never bluff a calling station.** A **calling station** calls far too often. Bet bigger
for value against him instead. (Theory + Self-play)

**R5. Count aggression.** A cautious player's first big raise is almost always strong. A player
who raises every time has a wide range, so you can fight back. A shove over your 4-bet is still
strong, even from him. (Self-play)

**R6. Use your image.** Your **image** is what the others think of you. After a long run of
folding, your bets look strong, so steal and bluff against tight players. Once you're caught
bluffing, stop and bet your strong hands bigger, because they'll call you more. After about three
aggressive pots, the player you keep attacking will fight back. (Self-play)

**R7. Watch for tilt.** **Tilt** is playing worse after a painful loss. A player who just
busted overplays one pair: bet your good hands for value against him. (Self-play, few players)

---

## 5. Worked hands

Real hands from the sessions, step by step.

### A read-based bluff that worked
*Session 4. The small blind holds 7♣6♣; the button opens to $8.*

1. **The read:** the button had folded to this player's last two 3-bets.
2. **3-bet to $30.** 76s plays well if called and can make straights (P6). The button calls.
3. **The flop is A♠ 8♦ 3♥.** An ace-high flop fits the 3-bettor's range (AA, AK, AQ) far more than the caller's (F1).
4. **C-bet $20 into $63.** It must work 20 ÷ 83 = 24% of the time. The button holds J♣10♦, misses, and folds. **+$33.**

### Top pair calling off against a set
*Session 3. The cutoff holds A♠J♥ and calls an early-position open. Flop: 7♥ 10♠ J♣.*

1. **The opener bets $16.** Top pair, top kicker raises to $48.
2. **The opener shoves for $446.** Calling costs $176 to win $473, so the call needs 37%.
3. **The range:** a cautious early-position opener who re-shoves on this flop has sets (77, TT, JJ), JT, or straights. Against that range AJ has about **25%** equity (R5, F4).
4. **The call loses.** He had 10♣10♦, which left AJ with 4%. **Fold.**

### KK folding on the river
*Session 3. KK 3-bets the button and makes small bets on A♠ A♣ 10♥. Turn Q♠, river 8♠.*

1. **River bet of $30:** the button had checked back the turn (F7). But the 8♠ completed a flush, so only better hands can raise (F5).
2. **The button, a passive player, raises to $95** for the first time all session (R5).
3. **The price:** calling $65 to win $277 needs 23%. KK beats only bluffs, and this player doesn't bluff. **Fold.** He had eights full. The mistake was the river bet, not the fold.

### AQ against a 5-bet shove
*Session 2. AQo has already 4-bet the same player twice. He 3-bets again, AQ 4-bets to $70, and he
shoves for $278.*

1. **The price:** calling $208 to win $560 needs 37%.
2. **The range:** a 5-bet shove is QQ+ or AK, even from an aggressive player (R5). AQ has about **25%** against that.
3. **AQ called and lost $278** to AK. **Fold.** The deeper mistake was the third light 4-bet against the same player (P8).

---

## 6. One-page summary

| Situation | Do this | Evidence |
|---|---|---|
| First in | Raise to 2.5–3 bb or fold; follow the opening chart | Theory |
| Big blind vs a button raise | Defend about 40% | Theory |
| Facing an open elsewhere | 3-bet (3× in position, 4× out of position) or fold | Theory |
| Facing a 4-bet | Shove QQ+/AK, fold the rest | Theory |
| Player 3-bets you a lot | 4-bet light with an A or K, heads-up, at most twice | Theory + Self-play |
| Dry high flop as the raiser | Small c-bet, often | Theory |
| Monotone or low connected flop | Check more | Theory |
| Raise, then more bets | Fold one pair | **Measured** |
| Before calling | Plan the whole line; know your pot odds | Theory |
| Raiser checks back the turn | Bet the river, unless it completes a draw | Theory + Self-play |
| Calling station | Never bluff; bet value bigger | Theory + Self-play |
| You've been folding a lot | Bluff and steal against tight players | Self-play |
| Unknown player bets big on the river | Believe it at low stakes | Self-play |

---

<details>
<summary><b>Theory check: where self-play agreed and disagreed with solvers</b></summary>

| Topic | Solvers and professionals | Claude self-play | Verdict |
|---|---|---|---|
| Open sizes | 2.5–3 bb, raise or fold | Raised to 2.7 bb, almost never limped | Agree |
| Opening ranges | About 15–18% early to 40–55% on the button | UTG 21%, button 76% | Claude was too loose |
| Big blind defense | About 40% against the button | Defended 73% | Claude defended far too wide |
| 3-bet sizes | 3× in position, 4× out of position | Similar | Agree |
| C-bets | High frequency only on dry, high boards | 78% on every kind of board | Claude c-bet too often |
| Light 4-bets | Polarised, with A5s-type blockers | Same, but players adjusted after 2 | Agree, plus an exploit limit |
| Calling big river bets | Defend by minimum defense against balanced players | These tables rarely bluffed big rivers | Exploit: fold more at these tables |

</details>

<details>
<summary><b>The offline bot and the learning loop</b></summary>

The bot (`holdem/players/strategy_bot.py`) plays the fundamentals but does not read people. A
genetic algorithm tuned its settings over hundreds of thousands of hands and found tuning
barely matters: every version was within about ±5–10 big blinds per 100 of the others. Claude's
lessons added a measured +4 per 100. See [How the strategy learns](LEARNING.md).

</details>

<details>
<summary><b>Evidence: the four sessions</b></summary>

| Session | Hands | Players | Setup |
|---|---|---|---|
| 1 | 30 | 5 Claude | Free play |
| 2 | 40 | 5 Claude + bot | 3 seats tested the strategy, 2 played freely |
| 3 | 80 | 6 Claude + bot | **Duplicate**: two tables, same cards, seats swapped |
| 4 | 80 | 12 Claude | Duplicate: readers vs rulebook players |

Session 4, the same seat with the same cards:

| Seat | Reader | Rulebook | Difference |
|---|---|---|---|
| 1 | −$271 | −$641 | +$370 |
| 2 | +$253 | −$27 | +$280 |
| 3 | +$68 | −$87 | +$155 |
| 4 | +$122 | −$143 | +$265 |
| 5 | +$387 | +$419 | −$32 |
| 6 | −$66 | −$14 | −$52 |

All hand histories, notes, journals and lessons are in `data/`.

</details>

## Sources

- **Opening ranges by seat:** [esports.gg, poker positions](https://esports.gg/guides/betting/poker-positions); [PokerTube, how to use a preflop chart](https://www.pokertube.com/article/how-to-use-a-preflop-chart-in-poker)
- **Defending and 3-betting against button opens:** [Poker Academy, 3-bet ranges (solver charts)](https://poker.academy/blog/post/what-is-a-3-bet-in-poker-a-theoretical-and-strategic-guide)
- **3-bet and 4-bet sizes:** [PokerStrategy glossary, 3-bet](https://www.pokerstrategy.com/glossary/3-bet_62/); [DeucesCracked, 3-bet strategy](https://www.deucescracked.com/blog/3-bet-range-strategy-cash-game-2026)
- **C-bet frequency by board:** [VIP-Grinders, continuation betting](https://www.vip-grinders.com/poker-strategy/continuation-betting/); [DeucesCracked, c-bet strategy](https://www.deucescracked.com/blog/continuation-bet-strategy-2026-nlhe-guide)
- **Minimum defense and bluff ratios:** [DeucesCracked, MDF explained](https://www.deucescracked.com/blog/poker-minimum-defense-frequency-mdf-explained-2026); [DeucesCracked, frequencies and balance](https://www.deucescracked.com/learn/frequencies-and-balance)
