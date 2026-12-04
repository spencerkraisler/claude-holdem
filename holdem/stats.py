"""Per-player statistics from a saved session file.

    python -m holdem.stats sessions/session_xxx.json

VPIP  = % of hands the player voluntarily put money in preflop
PFR   = % of hands the player raised preflop
AF    = aggression factor (bets + raises) / calls, postflop
WTSD  = % of hands that reached showdown, of those where the player saw the flop
"""
import json
import sys
from collections import defaultdict


def compute(data):
    names = data['names']
    n = len(names)
    hands = data['history']
    acts = data['actions']
    bb = data['bb']
    per = {p: defaultdict(int) for p in range(n)}
    by_hand = defaultdict(list)
    for a in acts:
        by_hand[a['hand']].append(a)
    for h in hands:
        hn = h['hand']
        dealt = [int(p) for p in h['hole']]
        seen_flop = set()
        for p in dealt:
            per[p]['hands'] += 1
        vpip, pfr = set(), set()
        for a in by_hand[hn]:
            p = a['seat']
            if a['street'] == 'preflop':
                if a['kind'] in ('call', 'raise', 'bet', 'allin'):
                    vpip.add(p)
                if a['kind'] in ('raise', 'bet', 'allin'):
                    pfr.add(p)
            else:
                seen_flop.add(p)
                if a['kind'] in ('bet', 'raise', 'allin'):
                    per[p]['aggr'] += 1
                elif a['kind'] == 'call':
                    per[p]['calls'] += 1
        for p in vpip:
            per[p]['vpip'] += 1
        for p in pfr:
            per[p]['pfr'] += 1
        for p in seen_flop:
            per[p]['saw_flop'] += 1
            if h['how'] == 'showdown' and str(p) in {str(k) for k in h['shown']}:
                per[p]['wtsd'] += 1
        for p in range(n):
            pos = h['positions'].get(p, h['positions'].get(str(p)))
            if pos:
                per[p]['pos_' + pos] += h['deltas'][p]
    rows = []
    for p in range(n):
        s = per[p]
        hn = max(1, s['hands'])
        net = data['stacks'][p] - data['stack'] * data['buyins'][p]
        rows.append({
            'name': names[p], 'hands': s['hands'], 'net': net, 'bb_per_100': round(net / bb / hn * 100, 1),
            'vpip': round(100 * s['vpip'] / hn), 'pfr': round(100 * s['pfr'] / hn),
            'af': round(s['aggr'] / s['calls'], 2) if s['calls'] else float(s['aggr']),
            'wtsd': round(100 * s['wtsd'] / s['saw_flop']) if s['saw_flop'] else 0,
            'by_position': {k[4:]: v for k, v in s.items() if k.startswith('pos_')},
        })
    return rows


def main():
    data = json.load(open(sys.argv[1]))
    rows = compute(data)
    print(f"{'player':12s} {'hands':>5s} {'net':>6s} {'bb/100':>7s} {'VPIP':>5s} {'PFR':>4s} {'AF':>5s} {'WTSD':>5s}")
    for r in rows:
        print(f"{r['name']:12s} {r['hands']:5d} {r['net']:+6d} {r['bb_per_100']:+7.1f} {r['vpip']:4d}% "
              f"{r['pfr']:3d}% {r['af']:5.2f} {r['wtsd']:4d}%")


if __name__ == '__main__':
    main()
