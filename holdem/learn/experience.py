"""Experience store: every decision from every session in one place, plus player statistics.

    python -m holdem.learn ingest

Reads data/*/session.json (and data/*/lessons_*.json) and writes data/experience/:
  decisions.jsonl   one row per action: situation, action, the player's stated reason, hand result
  lessons.jsonl     structured lessons players wrote after each session
  stats.json        behaviour statistics per player type (claude, bot), used to fit the Claude clone
"""
import json
from collections import defaultdict
from pathlib import Path

from ..players.strategy_bot import hand_code
from .genome import GENES, default_genome, clip

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'data'
OUT = DATA / 'experience'
SYM = {'♠': 's', '♥': 'h', '♦': 'd', '♣': 'c'}
BOARD_N = {'preflop': 0, 'flop': 3, 'turn': 4, 'river': 5}


def _cards(x):
    """Accept ['As','Kd'] or 'A♠ K♦' / '10♠' and return ['As', 'Kd']."""
    if isinstance(x, list):
        return x
    out = []
    for tok in str(x).split():
        if tok == '--':
            continue
        r, s = tok[:-1], tok[-1]
        out.append(('T' if r == '10' else r) + SYM[s])
    return out


def load_sessions():
    for path in sorted(DATA.glob('*/session*.json')):
        d = json.loads(path.read_text())
        yield path.parent.name + ('' if path.name == 'session.json' else '/' + path.stem), d


def decisions_of(name, d):
    kinds = d.get('kinds') or ['claude'] * len(d['names'])
    bb = d.get('bb', 3)
    hist = {h['hand']: h for h in d['history']}
    reasons = {}
    for r in d.get('reasons', []):
        reasons[(r['hand'], r['seat'], r.get('street'))] = reasons.get((r['hand'], r['seat'], r.get('street')), []) + [r]
    by_hand = defaultdict(list)
    for a in d['actions']:
        by_hand[a['hand']].append(a)
    rows = []
    for hn, acts in by_hand.items():
        h = hist.get(hn)
        if not h:
            continue
        hole = {int(k): _cards(v) for k, v in h['hole'].items()}
        board = _cards(h['board'])
        pf_raises, street_bets, cur_street = 0, 0, 'preflop'
        aggressor = None
        used = defaultdict(int)
        for a in acts:
            s, st = a['seat'], a['street']
            if st != cur_street:
                cur_street, street_bets = st, 0
            facing = (['none', 'open', '3bet', '4bet+'][min(pf_raises, 3)] if st == 'preflop'
                      else ['none', 'bet', 'raise'][min(street_bets, 2)])
            key = (hn, s, st)
            why = ''
            if key in reasons and used[key] < len(reasons[key]):
                why = reasons[key][used[key]].get('why', '')
                used[key] += 1
            rows.append({
                'session': name, 'hand': hn, 'seat': s, 'player': kinds[s] if s < len(kinds) else 'unknown',
                'pos': a['pos'], 'street': st, 'action': a['kind'], 'amount': a.get('amount'),
                'to_call': a['to_call'], 'pot': a['pot'], 'facing': facing,
                'was_aggressor': aggressor == s, 'hole': hole.get(s), 'code': hand_code(hole[s]) if s in hole else None,
                'board': board[:BOARD_N[st]], 'result_bb': round(h['deltas'][s] / bb, 2),
                'showdown': h['how'] == 'showdown', 'why': why})
            if a['kind'] in ('raise', 'bet'):
                if st == 'preflop':
                    pf_raises += 1
                    aggressor = s
                else:
                    street_bets += 1
    return rows


def compute_stats(rows):
    """Behaviour frequencies per player type."""
    out = {}
    for player in sorted({r['player'] for r in rows}):
        R = [r for r in rows if r['player'] == player]
        c = defaultdict(lambda: [0, 0])          # name -> [hits, chances]

        def add(name, hit):
            c[name][0] += int(hit)
            c[name][1] += 1
        for r in R:
            a, f, st, pos = r['action'], r['facing'], r['street'], r['pos']
            vol = a in ('call', 'raise', 'bet', 'allin')
            if st == 'preflop':
                if f == 'none' and pos != 'BB':
                    add(f'open_{pos}', a in ('raise', 'bet'))
                if f == 'open':
                    add('threebet', a == 'raise')
                    if pos == 'BB':
                        add('defend_bb', vol)
                    else:
                        add('cold_call', a == 'call')
                if f == '3bet':
                    add('fold_to_3bet', a == 'fold')
                    add('fourbet', a == 'raise')
                if f == '4bet+':
                    add('fold_to_4bet', a == 'fold')
            else:
                if st == 'flop' and r['was_aggressor'] and f == 'none':
                    add('cbet', a == 'bet')
                if f == 'bet':
                    add('fold_to_bet', a == 'fold')
                    add('raise_vs_bet', a == 'raise')
                add('postflop_aggr', a in ('bet', 'raise'))
        out[player] = {k: {'rate': round(h / n, 3), 'n': n} for k, (h, n) in sorted(c.items())}
    return out


def clone_genome(stats, prior_weight=6):
    """Fit a genome whose frequencies match a player type's observed frequencies.
    Each rate is shrunk toward the default genome when there are few observations."""
    g = default_genome()

    def rate(name, default):
        s = stats.get(name)
        if not s:
            return default
        return (s['rate'] * s['n'] + default * prior_weight) / (s['n'] + prior_weight)
    for pos in ('UTG', 'HJ', 'CO', 'BTN', 'SB'):
        g[f'open_{pos}'] = rate(f'open_{pos}', g[f'open_{pos}'])
    g['defend_bb'] = rate('defend_bb', 0.45) * 0.9
    tb = rate('threebet', 0.08)
    g['threebet_value'] = min(0.12, tb * 0.55)
    g['threebet_bluff'] = min(0.5, tb * 0.45 / 0.22)        # ~22% of hands carry an A/K blocker
    g['light_4bet'] = min(0.8, rate('fourbet', 0.2) * 2.0)
    g['call_3bet'] = min(0.2, (1 - rate('fold_to_3bet', 0.6)) * 0.12)
    g['cbet_air'] = max(0.0, min(0.8, (rate('cbet', 0.6) - 0.45) * 1.6))
    g['call_margin'] = 0.06 + (rate('fold_to_bet', 0.5) - 0.5) * 0.3
    g['bluff_freq'] = min(0.5, rate('postflop_aggr', 0.35) * 0.3)
    return clip(g)


def ingest():
    OUT.mkdir(parents=True, exist_ok=True)
    rows, lessons = [], []
    for name, d in load_sessions():
        rows += decisions_of(name, d)
    for lp in sorted(DATA.glob('*/lessons_*.json')):
        try:
            for item in json.loads(lp.read_text()):
                lessons.append({'session': lp.parent.name, 'player': lp.stem.replace('lessons_', ''), **item})
        except (json.JSONDecodeError, TypeError):
            pass
    (OUT / 'decisions.jsonl').write_text(''.join(json.dumps(r) + '\n' for r in rows))
    (OUT / 'lessons.jsonl').write_text(''.join(json.dumps(x) + '\n' for x in lessons))
    stats = compute_stats(rows)
    clone = clone_genome(stats.get('claude', {}))
    (OUT / 'stats.json').write_text(json.dumps({'stats': stats, 'claude_clone_genome': clone}, indent=1))
    n_claude = sum(1 for r in rows if r['player'] == 'claude')
    n_why = sum(1 for r in rows if r['why'])
    print(f'{len(rows)} decisions ({n_claude} by Claude, {n_why} with reasons), {len(lessons)} lessons')
    return rows, lessons, stats, clone
