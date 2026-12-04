"""Rank the 169 starting hands by equity against one random hand (run once; output is committed).

    python -m holdem.learn.preflop_table
"""
import json
import random
from pathlib import Path

from ..cards import DECK, RANKS, best_hand

OUT = Path(__file__).resolve().parent.parent / 'data' / 'preflop_rank.json'


def all_codes():
    codes = []
    for i, a in enumerate(RANKS[::-1]):
        for b in RANKS[::-1][i:]:
            if a == b:
                codes.append(a + b)
            else:
                codes += [a + b + 's', a + b + 'o']
    return codes


def example(code):
    if len(code) == 2:
        return [code[0] + 's', code[1] + 'h']
    return [code[0] + 's', code[1] + ('s' if code[2] == 's' else 'h')]


def main(sims=20000, seed=7):
    rng = random.Random(seed)
    rows = []
    for code in all_codes():
        hole = example(code)
        deck = [c for c in DECK if c not in hole]
        w = 0.0
        for _ in range(sims):
            s = rng.sample(deck, 7)
            a, b = best_hand(hole + s[2:]), best_hand(s[:2] + s[2:])
            w += 1 if a > b else 0.5 if a == b else 0
        combos = 6 if len(code) == 2 else 4 if code[2] == 's' else 12
        rows.append({'code': code, 'equity': round(w / sims, 4), 'combos': combos})
    rows.sort(key=lambda r: -r['equity'])
    cum = 0
    for r in rows:
        r['pct_start'] = round(cum / 1326, 5)      # share of all hands that are stronger
        cum += r['combos']
    OUT.write_text(json.dumps(rows, indent=0))
    print('wrote', OUT, 'top:', [r['code'] for r in rows[:8]], 'bottom:', [r['code'] for r in rows[-4:]])


if __name__ == '__main__':
    main()
