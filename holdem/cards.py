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


def best_hand(cards):
    """Best 5-card score from 5-7 cards."""
    return max(rank5(c) for c in combinations(cards, 5))


def hand_name(score):
    return HAND_NAMES[score[0]]
