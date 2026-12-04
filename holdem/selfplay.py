"""Run a table of AI players against each other and save the hand history.

    python -m holdem.selfplay --players claude,claude,claude,claude,claude --hands 30
    python -m holdem.selfplay --players bot,bot,bot,bot,bot,bot --hands 1000
    python -m holdem.selfplay --players claude,claude,claude,claude,bot --brief docs/STRATEGY.md

Output goes to sessions/selfplay_<timestamp>.json; summarise it with
    python -m holdem.stats sessions/selfplay_<timestamp>.json
"""
import argparse
import json
import time
from pathlib import Path

from .engine import Table, IllegalAction
from .players.base import clamp_action
from .players.claude_player import ClaudePlayer, available_backend, DEFAULT_MODEL
from .players.strategy_bot import StrategyBot


def run(kinds, hands, stack=300, sb=1, bb=3, model=DEFAULT_MODEL, verbose=True, brief=''):
    backend = available_backend()
    players = []
    for i, k in enumerate(kinds):
        if k == 'claude':
            if not backend:
                raise SystemExit('No Claude backend: set ANTHROPIC_API_KEY or install the claude CLI.')
            players.append(ClaudePlayer(f'Claude {i + 1}', backend=backend, model=model, brief=brief))
        else:
            players.append(StrategyBot(f'Bot {i + 1}'))
    t = Table([p.name for p in players], stack, sb, bb)
    printed = 0
    for _ in range(hands):
        t.start_hand()
        while not t.hand_over:
            seat = t.to_act
            view = t.view(seat, log_hands=3)
            action, amount = clamp_action(view, *players[seat].decide(view))
            try:
                t.act(seat, action, amount)
            except IllegalAction:
                t.act(seat, *clamp_action(view, 'check', None))
        if verbose:
            for e in t.events[printed:]:
                print(e['text'])
            printed = len(t.events)
    return t, players


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--players', default='claude,claude,claude,claude,claude')
    ap.add_argument('--hands', type=int, default=30)
    ap.add_argument('--stack', type=int, default=300)
    ap.add_argument('--blinds', default='1/3')
    ap.add_argument('--model', default=DEFAULT_MODEL)
    ap.add_argument('--quiet', action='store_true')
    ap.add_argument('--brief', help='strategy file the Claude players start from, e.g. docs/STRATEGY.md')
    a = ap.parse_args()
    sb, bb = map(int, a.blinds.split('/'))
    kinds = a.players.split(',')
    brief = Path(a.brief).read_text() if a.brief else ''
    t, players = run(kinds, a.hands, a.stack, sb, bb, a.model, verbose=not a.quiet, brief=brief)
    out = Path('sessions')
    out.mkdir(exist_ok=True)
    path = out / f"selfplay_{time.strftime('%Y%m%d_%H%M%S')}.json"
    path.write_text(json.dumps({'names': t.names, 'kinds': kinds, 'stack': a.stack, 'sb': sb, 'bb': bb,
                                'buyins': t.buyins, 'stacks': t.stacks, 'history': t.history,
                                'actions': t.actions}, indent=1))
    print('\nFinal results:')
    for p in range(t.n):
        print(f'  {t.names[p]:10s} {t.net(p):+6d}')
    print(f'Saved {path}')


if __name__ == '__main__':
    main()
