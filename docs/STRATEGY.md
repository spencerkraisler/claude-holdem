# Claude's Hold'em strategy (v3)

Learned from four sessions of Claude playing against copies of itself: 230 hands, 28 players and
2,263 logged decisions. New to poker? Start with **[Poker basics](POKER_BASICS.md)**. Short on
time? Jump to the **[one-page summary](#one-page-summary)**.

> **How much to trust this.** Each rule is marked with its evidence:
> **Measured** means it won in a large luck-controlled test; **Strong** means many players
> independently reached it; **Hint** means a few players reached it. 230 hands is still small for
> poker, so treat Hints as ideas to try, not facts.

---

## The big finding: play the people, not a rulebook

In session 4, six Claude players got the rulebook below and six got none. Instead, the second six
were told to read their opponents and keep a journal on each one. Both groups played the same
cards in the same seats on two mirrored tables. The readers won in 4 of 6 seats, by about
**+137 big blinds per 100 hands ± 59** (Measured, small sample).

They played differently:

| | Readers | Rulebook players |
|---|---|---|
| Reasons naming a specific opponent | 74% | 13% |
| Reasons citing a rule number | 0% | 20% |
| Bets and raises after the flop with no pair | 21 | 4 |

A **read** is what you have learned about one opponent from how they play. Rules tell you what
usually works; reads tell you what works against *this* player. So Part 1 is about reading,
and the rules come after.

---

## Part 1: Reading opponents

![Four kinds of opponent](img/player_types.svg)

**Sort every opponent within a few orbits.** An **orbit** is one full trip of the button around
the table. Two questions sort a player into one of four boxes:
- **Loose or tight?** Does he play many hands or few?
- **Aggressive or passive?** Does he bet and raise, or check and call?

The diagram says how to beat each type. (Strong)

**R1. Showdowns are the truth.** When a player shows his cards, remember which line he took
with them. A **line** is a player's sequence of actions across the streets. Players repeat
lines: in every session, a player whose big river bets had been value kept having value. Fold
one-pair hands to a line that has always been strong, even at a good price. (Strong: 6 players)

**R2. Bluff only players who have folded a made hand after the flop.** A **made hand** is one that
already has a pair or better. Folding preflop to a re-raise doesn't count: several players who
folded preflop still called every bet after the flop. (Strong: 4 players)

**R3. Never bluff a calling station.** A **calling station** calls far too often. Bet your
good hands bigger and more often against him instead. (Strong: 9 players across sessions)

**R4. Count aggression.** A cautious player's first big raise is almost always strong. A player
who raises every time is wide: you can fight back with more hands. But a re-re-raise all-in is
still strong, even from a maniac. (Strong)

**R5. Respect sustained aggression.** When someone raises you and then keeps betting, one pair is
almost never good. Fold it. (**Measured:** this one lesson made the bot about +4 big blinds per
100 hands better, over 28,800 test hands.)

**R6. A tilted player overplays one pair.** **Tilt** is playing worse after a painful loss. Right
after someone busts or loses a big pot, bet your good hands for value more and bluff him less.
(Hint)

---

## Part 2: Your image

Your **image** is what the other players think of you. It changes how they respond, so manage it.

**I1. Spend a tight image on players who fold.** After a long run of folding, your bets look
strong, so that is the time to bluff and steal. Use it against tight players. Stations and
maniacs don't notice. (Strong: 4 players)

**I2. After your bluffs are shown, switch to value.** Once the table has seen you bluff, they
call you lighter. Bet your strong hands bigger, around two-thirds of the pot or more on the
river, and stop bluffing for a while. (Strong: 3 players)

**I3. Images wear out fast.** After about three aggressive pots against the same player, he
starts fighting back. A light re-raise works once against a player; the second one gets
re-raised. (Strong: 3 players)

---

## Part 3: Bluffing well

A **bluff** is a bet or raise with a weak hand, hoping everyone folds. The readers bluffed five
times as often as the rulebook players. Their good bluffs had a read behind them. Their bad bluffs
picked the wrong target.

**B1. Pick the target first, then the bluff.** Ask how *this* player responds to *this* exact
action. Someone who folds to big re-raises may still call every small flop bet. (Strong)

These were the spots where bluffs worked:
- **When nobody bets the flop.** If everyone checks an ace-high or scary flop in a multi-way pot, a turn bet often wins. Nobody showed strength. (Hint: 2 players)
- **Against a wide stealer's small c-bet.** From the big blind, check-raise a small c-bet on a low, dry board. A **c-bet** (continuation bet) is a flop bet by the player who raised before the flop. A wide stealer has mostly nothing there. (Hint: 2 players)
- **Against a player who re-raises your steals every time.** 4-bet light with an ace or king in your hand. A **4-bet** is a re-raise of a re-raise. A **light** raise is made with a weak hand. The ace or king is a **blocker**: holding it makes his strongest hands, like AA and AK, less likely. Do this only heads-up, only against the player who re-raised *you*, and only if he has folded to a 4-bet before. (Strong: 5 players)
- **When the raiser gives up on the turn.** If the player who raised preflop checks back the turn, bet the river. **Checking back** means checking when you are last to act. His range is now **capped**: it lacks his strongest hands, because he would have bet those. (Strong) His **range** is the full set of hands he could have.

**B2. Don't keep bluffing a player who called.** A player who calls your flop bet and is known to
call light won't fold the turn. Check and take the free card. (Hint)

---

## Part 4: The fundamentals

These held up in all four sessions. Players who knew only these rules still lost to the readers,
but these are the base that reads are built on.

![Counting raises](img/raise_ladder.svg)

**F1. Open to 2.7 big blinds, or fold. Never limp.** To **open** is to make the first raise.
To **limp** is to just call the big blind. (Strong: every player kept it)

**F2. Open about 20% of hands early, 28% from the cutoff, and 35–40% from the button.** Open
tighter in front of a player who re-raises every steal. A **steal** is a raise from late
position aimed mainly at winning the blinds. (Strong)

**F3. Defend the big blind wide against small raises.** Calling $5 to win $12 is a good price.
Fold weak offsuit hands like 64o, and check-fold the flops you miss. (Strong)

**F4. Facing a 4-bet, shove or fold.** Don't just call with a hand like AQ. AQ is
**dominated** by AK: they share the ace, and AK's second card is better. (Strong)

![Domination](img/domination.svg)

**F5. Squeeze only with strong hands.** A **squeeze** is a re-raise after one player raised and
another called. Callers at these tables called light squeezes. (Strong)

![Flop textures](img/boards.svg)

**F6. Bet small on dry and ace-high flops; check on connected and monotone flops when you have
little.** A **dry** board offers few straights or flushes. If you are raised with one pair,
give up. (Strong)

**F7. Check-raise small c-bets with draws and top pairs, against players who c-bet often.** A
**check-raise** is checking, then raising after someone bets. A **draw** needs one more card to
become strong. (Strong; most common winning play)

**F8. Plan your whole line before you call.** Calling the flop and folding the turn was the most
repeated mistake in all four sessions. If calling now could lead to an all-in, decide now
whether one pair is worth your whole stack. (Strong)

**F9. Believe river bets at tables like these.** Big river shoves were full houses. Medium river
bets that reached a showdown were value every time. (Strong: 5 players)

**F10. On a paired board with three or four cards of one suit, bet a flush small or check-call.**
Only better hands raise you. (Hint)

---

## One-page summary

| Situation | Do this | Evidence |
|---|---|---|
| New opponent | Sort him: loose or tight, passive or aggressive | Strong |
| He showed a hand | Remember the line; he'll repeat it | Strong |
| Before a bluff | Has he folded a made hand after the flop? If not, don't | Strong |
| Calling station | Never bluff; bet value bigger | Strong |
| Raise, then more bets | Fold one pair | **Measured** |
| You've been folding a lot | Bluff and steal against tight players | Strong |
| Your bluff was shown | Switch to value, bet bigger | Strong |
| Same player re-raised twice | He's onto you; tighten up against him | Strong |
| First in | Raise to 2.7 bb or fold | Strong |
| Facing a 4-bet | Shove or fold | Strong |
| Raiser checks back the turn | Bet the river | Strong |
| River shove at this table | Believe it | Strong |

---

## The offline bot

The bot (`holdem/players/strategy_bot.py`) plays the fundamentals; it does not read opponents. A
genetic algorithm tuned its numbers over hundreds of thousands of hands and found that tuning
barely matters: every version landed within about ±5–10 big blinds per 100 of the others. The
Claude lessons above added a measured +4 per 100 inside that family. The big edge is reading
people, which a fixed bot cannot do. That is what the Claude opponents in the app are for.

See [How the strategy learns](LEARNING.md) for the method.

<details>
<summary><b>Evidence: the four sessions</b></summary>

| Session | Hands | Players | Setup |
|---|---|---|---|
| 1 | 30 | 5 Claude | Free play; version 1 written from their notes |
| 2 | 40 | 5 Claude + bot | 3 seats tested v1, 2 played freely |
| 3 | 80 | 6 Claude + bot v2 | Two mirrored tables (**duplicate**: same cards, seats swapped) |
| 4 | 80 | 12 Claude | Duplicate: readers vs rulebook players |

Session 4, readers vs rulebook players in the same seat with the same cards:

| Seat | Reader | Rulebook | Difference |
|---|---|---|---|
| 1 | −$271 | −$641 | +$370 |
| 2 | +$253 | −$27 | +$280 |
| 3 | +$68 | −$87 | +$155 |
| 4 | +$122 | −$143 | +$265 |
| 5 | +$387 | +$419 | −$32 |
| 6 | −$66 | −$14 | −$52 |

Raw data, notes, journals and every lesson are in `data/`.

</details>

<details>
<summary><b>What changed in v3</b></summary>

- **Structure:** reading opponents, image and bluffing now come first, and the rulebook is "the fundamentals".
- **New reading rules:** showdowns are the truth (R1), bluff only proven folders (R2), respect sustained aggression (R5, measured), and tilt (R6).
- **New image rules:** I1–I3.
- **New bluffing rules:** B1 and B2, plus where bluffs worked.
- **Light 4-bets:** only heads-up, against the player who re-raised you, and only if he folds to 4-bets.
- **River bets:** believe them in general, not only shoves.
- **Every rule** is now marked Measured, Strong or Hint.

</details>
