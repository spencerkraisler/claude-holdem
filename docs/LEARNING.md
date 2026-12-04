# How the strategy learns

The goal is to turn playing experience into a better strategy, and to *prove* each change helps.
Poker luck is huge, so the system is built around removing it.

## The loop

1. **Play.** Claude players play real sessions. Each logs a one-line reason with every action
   and, afterwards, structured lessons: a keep / change / drop / add verdict on each strategy rule,
   with evidence and a confidence level.
2. **Collect.** `python -m holdem.learn ingest` turns every session into one dataset in
   `data/experience/`:
   - `decisions.jsonl`: every action with its situation, cards, reason and result.
   - `lessons.jsonl`: every lesson.
   - `stats.json`: how each player type behaves, such as open rate by seat, 3-bet rate, c-bet rate and fold-to-bet rate.
3. **Clone.** Those stats fit a **Claude clone**: a cheap bot that plays with Claude's
   frequencies. Example: Claude c-bets 85% of flops and opens 72% of hands on the button.
   The clone lets strategies be tested over hundreds of thousands of free hands against
   Claude-like opponents.
4. **Propose.** Claude turns the lessons into concrete strategy changes, written as
   **genome** edits in `data/experience/candidates.json`. A genome is a strategy written as
   28 numbers, such as "open the top 45% of hands on the button".
5. **Evolve.** `python -m holdem.learn evolve` runs a competitive genetic algorithm.
   - **Players:** the population plays the Claude clone, bot v2, and a hall of fame of past champions.
   - **Breeding:** winners survive, and the rest are replaced by crossover and mutation.
   - **Seeding:** the population starts from the default genome, the clone and the lesson candidates.
6. **Prove.** A change is accepted only if it wins on decks it has never seen.

## Removing luck: duplicate poker

In **duplicate poker**, the same cards are dealt to every seating arrangement. Every
strategy plays every seat with every deck, so nobody wins just because they got the aces.
Results are reported as bb/100 ± one standard error.

## Three separate sets of decks

1. **Training decks:** used to rank strategies during evolution.
2. **Selection decks:** used to pick the champion from the finalists.
3. **Test decks:** used once, for the final verdict against bot v2, the default genome and the Claude clone.

This matters. The first run picked its champion on training decks, and it chose a strategy
that had just been lucky. That champion lost to bot v2 by 24 ± 16 bb/100.

## Commands

```bash
python -m holdem.learn ingest                    # sessions -> data/experience
python -m holdem.learn evolve --gens 25 --seeds 8
python -m holdem.learn all                       # both
```

Results land in `data/evolution/run_*.json`, with the champion genome, its validation numbers,
and a plain list of how it differs from the default.
