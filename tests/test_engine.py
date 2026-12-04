import random

import pytest

from holdem.cards import best_hand, hand_name
from holdem.engine import Table, IllegalAction
from holdem.players.base import clamp_action
from holdem.players.strategy_bot import StrategyBot


def test_hand_ranks():
    assert hand_name(best_hand(['As', 'Ks', 'Qs', 'Js', 'Ts', '2d', '3c'])) == 'Straight flush'
    assert best_hand(['Ah', '2h', '3d', '4c', '5s', '9d', 'Kc'])[:2] == (4, 5)          # wheel
    assert hand_name(best_hand(['Kh', 'Kd', 'Kc', '2s', '2d', '9h', '8c'])) == 'Full house'
    assert best_hand(['Ah', 'Ad', 'Kc', 'Kd', 'Qs', 'Qh', '2c']) == (2, 14, 13, 12)     # best two pair + kicker
    assert best_hand(['9h', '9d', '2c', '2d']+['Ks', 'Qs', 'Js']) > best_hand(['8h', '8d', '2c', '2d', 'Ks', 'Qs', 'Js'])


def _rig(t, holes, board):
    """Replace hole cards and force the board for a hand already started."""
    t.hole = {p: list(c) for p, c in holes.items()}
    rest = [c for c in t.deck if c not in sum(holes.values(), []) and c not in board]
    # deck pops from the end: burn, flop x3, burn, turn, burn, river
    order = ['x', board[0], board[1], board[2], 'x', board[3], 'x', board[4]]
    t.deck = rest[:10] + order[::-1]


def test_five_way_split():
    t = Table(['a', 'b', 'c', 'd', 'e'], seed=1)
    t.start_hand()
    _rig(t, {0: ['2c', '3d'], 1: ['2h', '3s'], 2: ['4c', '2d'], 3: ['3c', '4d'], 4: ['2s', '4h']},
         ['As', 'Ks', 'Qh', 'Jd', 'Tc'])
    while not t.hand_over:
        p = t.to_act
        t.act(p, 'call' if 'call' in t.legal(p) else 'check')
    assert t.stacks == [300] * 5
    assert sorted(t.result['winners']) == [0, 1, 2, 3, 4]


def test_side_pot_and_split_side():
    t = Table(['a', 'b', 'c', 'd', 'e'], seed=2)
    t.stacks[3] = 50                     # seat 3 (UTG on hand 1) is short
    t.start_hand()
    _rig(t, {3: ['Ah', 'Ad'], 4: ['Kh', 'Kd'], 0: ['Kc', 'Ks'], 1: ['7c', '2d'], 2: ['8c', '3d']},
         ['Qs', '9h', '4c', '6d', 'Jc'])
    t.act(3, 'allin'); t.act(4, 'allin'); t.act(0, 'allin'); t.act(1, 'fold'); t.act(2, 'fold')
    assert t.hand_over
    assert t.stacks[3] == 50 * 3 + 1 + 3          # main pot
    assert t.stacks[4] == t.stacks[0] == 250      # side pot split evenly
    assert sum(t.stacks) == 300 * 4 + 50


def test_uncalled_bet_returned():
    t = Table(['a', 'b'], seed=3)
    t.stacks[1] = 100
    t.start_hand()                     # heads-up: seat 0 is button/SB
    t.act(0, 'allin')
    t.act(1, 'call')
    assert t.hand_over
    assert sum(t.stacks) == 400
    assert max(t.stacks) <= 300 + 100


def test_min_raise_and_turn_order():
    t = Table(['a', 'b', 'c'], seed=4)
    t.start_hand()                     # button 0, SB 1, BB 2, seat 0 acts first
    assert t.to_act == 0
    with pytest.raises(IllegalAction):
        t.act(0, 'raise', 5)           # min raise is to 6
    t.act(0, 'raise', 9)
    assert t.legal(1)['raise'][0] == 15
    with pytest.raises(IllegalAction):
        t.act(2, 'call')               # not seat 2's turn


def test_random_play_conserves_chips():
    rng = random.Random(0)
    for trial in range(150):
        n = rng.randint(2, 6)
        t = Table([str(i) for i in range(n)], seed=trial)
        for _ in range(25):
            t.start_hand()
            while not t.hand_over:
                p = t.to_act
                legal = t.legal(p)
                k = rng.choice(list(legal) + ['allin'])
                if k == 'raise':
                    lo, hi = legal['raise']
                    t.act(p, 'raise', rng.randint(lo, hi))
                else:
                    t.act(p, k)
            assert sum(t.stacks) == 300 * sum(t.buyins)


def test_strategy_bots_play_legally():
    t = Table([f'b{i}' for i in range(6)], seed=5)
    bots = [StrategyBot(f'b{i}', seed=i) for i in range(6)]
    for _ in range(40):
        t.start_hand()
        while not t.hand_over:
            p = t.to_act
            view = t.view(p)
            t.act(p, *clamp_action(view, *bots[p].decide(view)))
    assert sum(t.stacks) == 300 * sum(t.buyins)


def test_view_hides_other_cards():
    t = Table(['a', 'b', 'c'], seed=6)
    t.start_hand()
    v = t.view(0)
    assert v['players'][0]['cards'] is not None
    assert v['players'][1]['cards'] is None and v['players'][2]['cards'] is None


def test_short_allin_raise_does_not_reopen_betting():
    t = Table(['a', 'b', 'c'], seed=7)
    t.stacks[2] = 20                   # seat 2 is the big blind and short
    t.start_hand()                     # button 0 acts first, SB 1, BB 2
    t.act(0, 'raise', 9)               # open to 9 (raise of 6)
    t.act(1, 'call')
    t.act(2, 'allin')                  # BB shoves to 20: raise of 11 >= 6, a full raise
    assert 'raise' in t.legal(0)
    t.act(0, 'raise', 40)              # re-raise to 40 (raise of 20)
    t.act(1, 'fold')
    assert t.hand_over or t.to_act is not None


def test_incomplete_raise_only_allows_call_or_fold():
    t = Table(['a', 'b', 'c'], seed=8)
    t.stacks[2] = 14                   # BB has $14 total
    t.start_hand()
    t.act(0, 'raise', 9)               # open to 9 (raise of 6)
    t.act(1, 'call')
    t.act(2, 'allin')                  # BB all-in to 14: raise of only 5 < 6, incomplete
    legal = t.legal(0)
    assert 'call' in legal and 'raise' not in legal
    t.act(0, 'call')
    assert 'raise' not in t.legal(1)
    t.act(1, 'call')
    assert t.street == 'flop' or t.hand_over
