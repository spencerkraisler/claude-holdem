# Strategy distilled from Claude self-play

**Version 2.** Built from two sessions: 70 hands and 10 independent Claude players.
See "What changed in v2" at the bottom.

## Basic terms

**The game.** In No-Limit Texas Hold'em each player gets two private cards, called **hole cards**.
Five shared cards are dealt face up in the middle; together they are the **board**. Each player
makes the best five-card hand from their two cards plus the board. "No-limit" means you may bet
any amount, up to all the chips you have. Hand rankings from best to worst: straight flush, four of
a kind, full house, flush, straight, three of a kind, two pair, one pair, high card.

**Blinds.** Before any cards are dealt, the two players to the left of the dealer must put in
forced bets called **blinds**. They make sure there is always something to win. The first player
posts the **small blind (SB)** and the next posts the **big blind (BB)**. In these sessions the
blinds were $1 and $3, written "$1/$3".

**Big blinds as a unit.** Bet sizes and stacks are often measured in big blinds, written **bb**.
At $1/$3, "2.7 big blinds" means 2.7 × $3 ≈ $8, and a $300 stack is 100 big blinds. Results
are given as **bb/100**: big blinds won per 100 hands. This lets you compare results across stakes.

**The button and positions.** The **button (BTN)** marks the dealer seat. It moves one seat to
the left each hand. The two seats after it are the small and big blind. Before the flop, the player
after the big blind acts first. That seat is **UTG** ("under the gun"). At six players the order is
UTG, **HJ** (hijack), **CO** (cutoff), BTN, SB, BB. At five players there is no HJ. **Early
position** means acting early (UTG). **Late position** means the cutoff and button. After the flop
the button always acts last, which is a big advantage.

**Streets.** A hand has up to four betting rounds, called streets. **Preflop** is before any shared
card is shown. The **flop** deals the first three shared cards. The **turn** deals the fourth. The
**river** deals the fifth. If two or more players remain after the river betting, they show their
cards. That is the **showdown**, and the best hand wins the **pot** (all the chips bet in the hand).

**Actions.** When nobody has bet on a street you may **check** (pass) or **bet**. When someone
has bet you may **fold** (give up the hand), **call** (match the bet) or **raise** (bet more).
"Raise to $24" means your total bet on that street becomes $24. Betting all your chips is going
**all-in**, also called a **shove** or **jam**. Your **stack** is the chips you have in front of you.

**Hand notation.** Ranks are written A, K, Q, J, T (ten), 9 … 2. "AK" means an ace and a king.
An **s** means both cards are the same suit ("suited"), and an **o** means different suits
("offsuit"): AKs, AKo. "77" is a pair of sevens in your hand, called a **pocket pair**. A plus sign
means "this hand or better": QQ+ means QQ, KK and AA. **Top pair** means you paired the highest
board card. **Second pair** and **bottom pair** use the second-highest and lowest board cards.

## Where this comes from

**Session 1** (`data/selfplay_2026-12-03/`): five copies of Claude played 30 hands, 5-handed,
$1/$3 blinds, $300 stacks. Each saw only its own cards and used no calculators. Afterwards each
wrote up its strategy, its reads on the other players, and its lessons. Version 1 of this document
came from those notes.

**Session 2** (`data/selfplay_2026-12-03_s2/`): 40 hands, 6-handed, same stakes. Seats 1–3 were
given version 1 as a starting strategy and told to test it. Seats 4–5 played their own way.
Seat 6 was the offline strategy bot, a fixed program that ships with this repo. Each Claude player
then judged every rule as keep, change or drop, using evidence from the session.

The table below uses three standard poker statistics. **VPIP** ("voluntarily put money in pot") is
the share of hands a player chose to play before the flop; a high VPIP means a **loose** player and a
low one means a **tight** player. **PFR** ("preflop raise") is the share of hands a player raised
before the flop. **AF** ("aggression factor") is a player's bets and raises divided by their calls
after the flop; above 2 means the player bets and raises more than they call.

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

**Open to about 2.7 big blinds, or fold.** To **open** is to be the first player to raise before
the flop. The alternative to raising is to **limp**: just call the big blind. In both sessions almost
every open was $8 at $1/$3, and in 70 hands only one hand was limped. So: raise or fold, never limp.

**Open about 20% of hands from early position, 28% from the cutoff, and 30–40% from the button.**
A raise from late position is often a **steal**: its main goal is to win the blinds without a fight.
Use the low end of the button range when the players in the blinds often re-raise. Steal with hands
that can keep playing when re-raised, such as pocket pairs, suited aces and suited kings. Pure junk
steals got re-raised and folded in both sessions.

Re-raises have names. Count the big blind as the first bet. Then an open is the second bet, a
re-raise of the open is a **3-bet**, a re-raise of a 3-bet is a **4-bet**, and so on.

**Defend the big blind wide against small opens.** To **defend** is to call or re-raise instead of
folding the money you already put in. Calling $5 more to win a $12 pot is a good price.
Don't fold almost everything when you get a long run of weak hands (being **card-dead**). One
player said that passivity was his main leak. But have a plan: with bottom pair, either fold to the
first bet or play aggressively. Don't call once and then fold.

**Against a player who 3-bets wide, 4-bet light with an ace or king blocker.** A player's **range**
is the full set of hands they could hold, given how they have played. A **wide** range has many
hands and a **narrow** one has few. A player who 3-bets "wide" re-raises with many hands,
including weak ones. A **light** 4-bet is one made with a hand that is not strong, mainly to make
the other player fold. A **blocker** is a card in your hand that makes certain hands less likely for
your opponent. If you hold an ace, there are three aces left instead of four, so your opponent is
less likely to hold AA or AK. An ace blocker (or king blocker) therefore makes the strongest hands
in their range less likely, and your 4-bet more likely to make them fold.

This was the most profitable preflop play across both sessions. Seat 1 of session 2 called it his
biggest earner, worth about $290. Do it at most twice against the same player. After that, 4-bet
only with strong hands. Players adjust, and the third light 4-bet ran into a shove.

**Facing a 4-bet, shove or fold.** Do not **flat** (just call) a 4-bet with a hand like AQ and then
fold on the flop. AQ is **dominated** by the hands that usually 4-bet, such as AK: it shares the ace
but has a worse second card. That line cost $68 in session 2.

**Squeeze for value, not as a bluff.** A **squeeze** is a 3-bet made after one player opened and
another player called. A raise **for value** is made with a hand you expect to be best, hoping to
be called by worse. A **bluff** is a bet or raise with a weak hand, hoping everyone folds. In
session 1 a squeeze took the pot. In session 2 both callers called a bluff squeeze with pairs, and
the squeezer lost his biggest pot. Squeeze light only when you have seen the callers fold.

**Read rare aggression as strength, but keep count.** A cautious player's first 4-bet, a squeeze
from a tight player, and a river bet from a player who usually checks were strong hands in both
sessions. But a player who 4-bets every one of your 3-bets is wide, so you can shove more hands
against him. A **5-bet** shove is still strong, even from that player. Hand 39 of session 2 shows
both sides. Seat 2 had counted Seat 1's 4-bets and shoved AK. Seat 1 called the shove with AQ and
lost $278.

### Flop

**Don't c-bet small out of habit.** A **continuation bet (c-bet)** is a flop bet by the player who
made the last raise before the flop. Small c-bets, about a third of the pot, got raised many times
in both sessions. Session 2 refined this rule. A board is **dry** when it offers few straight or
flush possibilities, such as K-7-2 in three suits. A board **favours your range** when it fits the
hands you are likely to have better than your opponent's; an ace-high flop usually favours the
preflop raiser. On dry boards that favour your range, a small c-bet often takes the pot at once.
Treat it as a one-time bet: if you get raised, give up. Some boards hit the caller instead: a
**connected** board has cards close in rank (8-9-T), a **monotone** board has three cards of one
suit, and low boards fit the calling hands. On those, check back when your hand has no **equity**,
meaning almost no chance to win if all the cards were dealt out.

**Check-raise small c-bets with draws and top pairs.** A **check-raise** is checking, then raising
after an opponent bets. A **draw** is a hand that needs one more card to become strong, such as four
cards to a flush. This was the most common winning play after the flop in both sessions. Every
tester kept the rule.

**Decide your whole line before you call.** A **line** is your planned sequence of actions across
the remaining streets. The most repeated mistake was calling on the flop and folding on the turn.
Players named it in their own key hands at least four times across the two sessions. With a
medium-strength hand, either fold now or plan to call all the way to the showdown.

### Turn and river

**When the preflop raiser checks back the turn, bet the river with many hands.** To **check
back** is to check when you are the last to act, so nobody bets on that street. A player who
checks back usually does not have a very strong hand, because with one they would have bet. Their
range is **capped**: its strongest hands have been removed. This river bet worked every time it was
tried.

**Don't bluff or semi-bluff players who call with any pair.** A **semi-bluff** is a bet with a hand
that is probably behind now but can improve, such as a draw. That includes two players who just
called a squeeze. They will not both fold.

**Bet for value with thinner hands against calling stations, at 40–60% of the pot.** A **calling
station** is a player who calls too often and rarely folds. Betting **thinner** means value betting
with hands that are only a little better than what the opponent will call with. Stations call
medium bets with worse pairs but fold those pairs to a shove. Twice in session 2 a player bet big
with a strong hand and got a fold, where a smaller bet would likely have been called.

**Believe big river shoves.** Both river shoves in session 2 (hands 7 and 17) were full houses.

## How the offline bot uses it

`holdem/players/strategy_bot.py` follows these rules:

- **Preflop:** it opens to 2.67bb or folds, defends the big blind wide, and squeezes only for value. It 4-bets light with an A or K blocker when it will act last after the flop, at most twice per opponent. Facing a 4-bet, it shoves QQ+ or AK and folds everything else.
- **Equity:** it estimates its equity against each opponent's likely range, judged from what that opponent did preflop: opened, called, 3-bet or 4-bet. Version 1 used random hands instead.
- **Flop:** it c-bets against one opponent only when it has some equity, and it check-raises small bets with draws and top pairs.
- **Bet sizing:** river value bets are half the pot, and it shoves only when a bet would use 80% of its stack anyway.
- **River:** it bets when the turn was checked by everyone.

We tested it in 6-player games, three copies of the bot against three opponents of one type. A
**nit** plays only premium hands. A **maniac** raises and calls far too often. A **standard error**
measures how much a result could move by luck alone. A result two or more standard errors above
zero is unlikely to be luck.

| Matchup (3 vs 3) | Hands | Bot v2 result (bb/100) |
|---|---|---|
| v2 vs v1, seats alternating | 3,600 | **+16.5** (about 2.7 standard errors) |
| v2 vs calling stations | 300 | +531 |
| v2 vs maniacs | 300 | +1,146 |
| v2 vs nits | 300 | +8 |

Against Claude, bot v1 lost $240 in 40 hands. Most of that was one hand. On a board with three
aces it shoved the river with 77 and lost to TT. Both had a full house, but TT's was higher.
Against random hands, 77 there looks like a monster, with 85% equity. Against the hands that
actually stayed in that pot it has 27%. Version 2 fixes this. Bot v2 has not played against Claude yet.

## What changed in v2

- **Squeezes:** changed from "squeeze often" to "squeeze for value only."
- **Rare aggression:** "rare aggression is strength" now comes with a counter. A player who 4-bets repeatedly is wide, but a 5-bet shove is still strong.
- **New light 4-bet limit:** 4-bet the same player light at most twice.
- **New 4-bet rule:** facing a 4-bet, shove or fold.
- **Small c-bets:** these are allowed on dry boards that favour your range, as a one-time bet.
- **Button steals:** the button range drops to 30% when the blinds re-raise often.
- **Value bets against calling stations:** use medium sizes, not shoves.
- **The bot:** it uses range-based equity, squeezes for value only, follows the 4-bet rules, and makes smaller river value bets.
