# Claude Hold'em

Play No-Limit Texas Hold'em in your browser against five Claude opponents.

Each Claude opponent sees only its own cards and the public action, keeps its own notes on how
the other players play, and decides every move itself. If no Claude connection is available,
those seats are played by an offline bot built from the strategy in `docs/STRATEGY.md`.
That strategy was distilled from Claude playing against copies of itself.

## Setup

Requires Python 3.10+.

```bash
git clone https://github.com/spencerkraisler/claude-holdem
cd claude-holdem
pip install -e .
```

Connect the opponents to Claude in **one** of these ways (the app picks whichever it finds):

- **Claude Code CLI** (uses your existing Claude login): install [Claude Code](https://docs.claude.com/en/docs/claude-code) and run `claude` once to sign in.
- **Anthropic API key**: `pip install -e '.[api]'` and `export ANTHROPIC_API_KEY=sk-ant-...`

## Play

```bash
python -m holdem
```

Your browser opens to the table. Pick your opponents, stack size and blinds, and you're dealt in.

## Other commands

```bash
python -m holdem.selfplay --players claude,claude,claude,claude,claude --hands 30   # Claude vs Claude
python -m holdem.stats sessions/<file>.json                                         # VPIP, PFR, aggression, bb/100
python -m holdem.learn all --gens 25                                                # learn from experience (docs/LEARNING.md)
pytest                                                                              # tests
```

Docs: [Poker basics](docs/POKER_BASICS.md) · [Strategy](docs/STRATEGY.md) · [How the strategy learns](docs/LEARNING.md)
