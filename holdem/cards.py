"""Cards, deck and 7-card hand evaluation."""
from collections import Counter
from itertools import combinations

RANKS = '23456789TJQKA'
SUITS = 'shdc'
SUIT_SYMBOL = {'s': '♠', 'h': '♥', 'd': '♦', 'c': '♣'}
DECK = [r + s for r in RANKS for s in SUITS]
HAND_NAMES = ['High card', 'Pair', 'Two pair', 'Three of a kind', 'Straight',
              'Flush', 'Full house', 'Four of a kind', 'Straight flush']


def rank_value(card):
    """2..14 for a card like 'As'."""
    return RANKS.index(card[0]) + 2


def pretty(cards):
    """'As Td' -> 'A♠ 10♦'."""
    if not cards:
        return '--'
    return ' '.join(c[0].replace('T', '10') + SUIT_SYMBOL[c[1]] for c in cards)


def rank5(cards):
    """Score a 5-card hand. Larger tuples are better hands."""
    vals = sorted((rank_value(c) for c in cards), reverse=True)
    flush = len({c[1] for c in cards}) == 1
    uniq = sorted(set(vals), reverse=True)
    straight, top = False, None
    if len(uniq) == 5:
        if uniq[0] - uniq[4] == 4:
            straight, top = True, uniq[0]
        elif uniq == [14, 5, 4, 3, 2]:  # wheel
            straight, top = True, 5
    groups = sorted(Counter(vals).items(), key=lambda x: (x[1], x[0]), reverse=True)
    counts = [g[1] for g in groups]
    ranks = [g[0] for g in groups]
    if straight and flush:
        return (8, top)
    if counts[0] == 4:
        return (7, ranks[0], ranks[1])
    if counts[0] == 3 and counts[1] == 2:
        return (6, ranks[0], ranks[1])
    if flush:
        return (5, *vals)
    if straight:
        return (4, top)
    if counts[0] == 3:
        return (3, *ranks)
    if counts[0] == 2 and counts[1] == 2:
        return (2, *ranks)
    if counts[0] == 2:
        return (1, *ranks)
    return (0, *vals)


def best_hand_slow(cards):
    """Best 5-card score by checking every 5-card subset (reference implementation)."""
    return max(rank5(c) for c in combinations(cards, 5))


_VAL = {r: i + 2 for i, r in enumerate(RANKS)}


def _straight_top(vals):
    """Highest straight top card in a set of rank values, or 0."""
    if 14 in vals:
        vals = vals | {1}
    run, best = 0, 0
    for v in range(14, 0, -1):
        if v in vals:
            run += 1
            if run >= 5:
                return v + 4
        else:
            run = 0
    return best


def best_hand(cards):
    """Best 5-card score from 5-7 cards. Same results as best_hand_slow, about 10x faster."""
    vals = [_VAL[c[0]] for c in cards]
    suits = [c[1] for c in cards]
    # flush / straight flush
    for s in 'shdc':
        if suits.count(s) >= 5:
            fv = sorted((v for v, su in zip(vals, suits) if su == s), reverse=True)
            sf = _straight_top(set(fv))
            if sf:
                return (8, sf)
            flush = (5, *fv[:5])
            break
    else:
        flush = None
    counts = {}
    for v in vals:
        counts[v] = counts.get(v, 0) + 1
    groups = sorted(counts.items(), key=lambda x: (x[1], x[0]), reverse=True)
    if groups[0][1] == 4:
        kicker = max(v for v in counts if v != groups[0][0])
        return (7, groups[0][0], kicker)
    trips = [v for v, c in groups if c == 3]
    pairs = [v for v, c in groups if c == 2]
    if trips and (len(trips) > 1 or pairs):
        second = max(trips[1:] + pairs)
        return (6, trips[0], second)
    if flush:
        return flush
    st = _straight_top(set(vals))
    if st:
        return (4, st)
    singles = sorted((v for v, c in counts.items() if c == 1), reverse=True)
    if trips:
        return (3, trips[0], *singles[:2])
    if len(pairs) >= 2:
        rest = sorted([v for v in counts if v not in pairs[:2]], reverse=True)
        return (2, pairs[0], pairs[1], rest[0])
    if pairs:
        return (1, pairs[0], *singles[:3])
    return (0, *singles[:5])


def hand_name(score):
    return HAND_NAMES[score[0]]
