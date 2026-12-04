"""A strategy written as numbers (a genome), and a bot that plays any genome.

Preflop ranges are "the strongest X% of hands", using holdem/data/preflop_rank.json.
Postflop play uses range-aware equity (see strategy_bot.equity) and the genome's thresholds.
"""
import json
import random
from pathlib import Path

from ..players.base import Player
from ..players.strategy_bot import equity, hand_actions, hand_code, opponent_range

RANK = json.loads((Path(__file__).resolve().parent.parent / 'data' / 'preflop_rank.json').read_text())
PCT = {r['code']: r['pct_start'] for r in RANK}          # 0.0 = strongest hand (AA)

# name: (low, high, default). Defaults approximate strategy bot v2.
GENES = {
    'open_UTG':        (0.05, 0.45, 0.18),   # share of hands opened from each seat
    'open_HJ':         (0.05, 0.55, 0.22),
    'open_CO':         (0.08, 0.65, 0.30),
    'open_BTN':        (0.10, 0.85, 0.45),
    'open_SB':         (0.08, 0.80, 0.38),
    'defend_bb':       (0.08, 0.80, 0.40),   # big blind calls a single open with this share
    'call_open':       (0.00, 0.25, 0.08),   # cold-call an open in position (beyond the 3-bet range)
    'threebet_value':  (0.01, 0.12, 0.045),  # 3-bet for value with the top X%
    'threebet_bluff':  (0.00, 0.50, 0.05),   # chance to 3-bet light with an A/K blocker
    'call_3bet':       (0.00, 0.20, 0.07),   # call a 3-bet with the top X%
    'fourbet_value':   (0.008, 0.06, 0.027), # 4-bet / jam vs 4-bets with the top X% (QQ+, AK = 2.6%)
    'light_4bet':      (0.00, 0.80, 0.30),   # chance to 4-bet light with a blocker in position
    'open_size':       (2.0, 3.5, 2.67),     # in big blinds
    'threebet_mult':   (2.5, 4.5, 3.3),
    'value_eq':        (0.40, 0.80, 0.56),   # equity to bet for value
    'raise_eq':        (0.55, 0.92, 0.72),   # equity to raise a bet
    'checkraise_eq':   (0.25, 0.70, 0.42),
    'checkraise_freq': (0.00, 1.00, 0.60),
    'cbet_eq':         (0.10, 0.60, 0.33),   # c-bet heads-up with at least this equity
    'cbet_air':        (0.00, 0.80, 0.00),   # extra chance to c-bet with less equity
    'bluff_freq':      (0.00, 0.50, 0.10),   # bet when checked to with little equity
    'river_stab':      (0.00, 1.00, 0.45),   # bet the river after the turn checks through
    'size_small':      (0.20, 0.60, 0.33),   # pot fraction for c-bets and stabs
    'size_value':      (0.33, 1.20, 0.60),
    'size_river':      (0.30, 1.20, 0.50),
    'call_margin':     (-0.05, 0.20, 0.06),  # extra equity over pot odds needed to call
    'bet_discount':    (0.00, 0.45, 0.18),   # how much a bigger bet shrinks our equity estimate
    'commit_frac':     (0.50, 1.00, 0.80),   # shove if a bet would use this share of the stack
}


def default_genome():
    return {k: v[2] for k, v in GENES.items()}


def clip(g):
    return {k: min(GENES[k][1], max(GENES[k][0], float(g.get(k, GENES[k][2])))) for k in GENES}


def random_genome(rng):
    return {k: rng.uniform(lo, hi) for k, (lo, hi, _) in GENES.items()}


def mutate(g, rng, rate=0.25, scale=0.12):
    out = dict(g)
    for k, (lo, hi, _) in GENES.items():
        if rng.random() < rate:
            out[k] = g[k] + rng.gauss(0, scale * (hi - lo))
    return clip(out)


def crossover(a, b, rng):
    return {k: (a[k] if rng.random() < 0.5 else b[k]) for k in GENES}


class GenomeBot(Player):
    kind = 'bot'

    def __init__(self, name, genome=None, seed=None, sims=80, label=None):
        super().__init__(name)
        self.g = clip(genome or default_genome())
        self.rng = random.Random(seed)
        self.sims = sims
        self.label = label or name
        self.light4 = {}
        self.last_reason = ''

    # -- helpers
    def _raise_to(self, legal, target):
        lo, hi = legal['raise']
        t = int(round(max(lo, min(hi, target))))
        if t >= self.g['commit_frac'] * hi:
            t = hi
        return ('raise', t)

    @staticmethod
    def _fold(legal):
        return ('check', None) if 'check' in legal else ('fold', None)

    def decide(self, view):
        me = view['players'][view['seat']]
        legal = view['legal']
        hist = hand_actions(view)
        if view['street'] == 'preflop':
            a = self._preflop(view, me, legal, hist)
        else:
            a = self._postflop(view, me, legal, hist)
        self.last_reason = f'{self.label}: {a[0]}'
        return a

    # -- preflop
    def _preflop(self, view, me, legal, hist):
        g, bb, pos = self.g, view['bb'], me['position']
        code = hand_code(me['cards'])
        p = PCT[code]
        raises = [h for h in hist if h[2] == 'raises to']
        callers = 0
        if raises:
            last = max(i for i, h in enumerate(hist) if h[2] == 'raises to')
            callers = sum(1 for h in hist[last + 1:] if h[2] == 'calls')
        limpers = sum(1 for h in hist if h[2] == 'calls') if not raises else 0
        blocker = code[0] in 'AK' and p > g['threebet_value']
        in_pos = pos in ('BTN', 'CO', 'BTN/SB')
        cur = view['current_bet']
        call_frac = legal.get('call', 0) / max(1, me['stack'] + me['bet'])

        if not raises:
            if pos == 'BB' and 'check' in legal:
                if p < g['threebet_value'] * 2 and 'raise' in legal:
                    return self._raise_to(legal, bb * (3 + limpers))
                return ('check', None)
            key = 'open_' + ('BTN' if pos == 'BTN/SB' else pos)
            if p < g.get(key, g['open_CO']) and 'raise' in legal:
                return self._raise_to(legal, bb * (g['open_size'] + limpers))
            return self._fold(legal)
        if len(raises) == 1:
            if p < g['threebet_value'] and 'raise' in legal:
                return self._raise_to(legal, cur * (g['threebet_mult'] + callers))
            if blocker and not callers and 'raise' in legal and self.rng.random() < g['threebet_bluff']:
                return self._raise_to(legal, cur * g['threebet_mult'])
            if pos == 'BB' and p < g['defend_bb'] and cur <= 4 * bb:
                return ('call', None)
            if in_pos and p < g['threebet_value'] + g['call_open'] and call_frac < 0.15:
                return ('call', None)
            return self._fold(legal)
        if len(raises) == 2:
            who = raises[-1][1]
            if p < g['fourbet_value'] and 'raise' in legal:
                return self._raise_to(legal, cur * 2.3)
            if in_pos and blocker and 'raise' in legal and self.light4.get(who, 0) < 2 \
                    and self.rng.random() < g['light_4bet']:
                self.light4[who] = self.light4.get(who, 0) + 1
                return self._raise_to(legal, cur * 2.3)
            if p < g['call_3bet'] and call_frac < 0.35:
                return ('call', None)
            return self._fold(legal)
        if p < g['fourbet_value']:
            return ('allin', None) if 'raise' in legal else ('call', None)
        return self._fold(legal)

    # -- postflop
    def _postflop(self, view, me, legal, hist):
        g, name = self.g, me['name']
        live = [q for q in view['players'] if not q['folded'] and q['seat'] != me['seat']]
        opp = max(1, len(live))
        ranges = [opponent_range(q['name'], hist) for q in live] or [None]
        eq = equity(me['cards'], view['board'], ranges, self.sims)
        pot, to_call, street = view['pot'], view['to_call'], view['street']
        r = self.rng.random()
        pf_raises = [h for h in hist if h[0] == 'preflop' and h[2] == 'raises to']
        aggressor = bool(pf_raises) and pf_raises[-1][1] == name
        this = [h for h in hist if h[0] == street]
        i_checked = any(h[1] == name and h[2] == 'checks' for h in this)
        prev = {'turn': 'flop', 'river': 'turn'}.get(street)
        checked_through = prev and not any(h[0] == prev and h[2] in ('bets', 'raises to') for h in hist)
        bb = view['bb']
        if to_call == 0:
            if 'raise' not in legal:
                return ('check', None)
            if eq > g['value_eq']:
                size = g['size_river'] if street == 'river' else g['size_value']
                return self._raise_to(legal, max(bb, size * pot))
            if street == 'flop' and aggressor and opp == 1 and (eq > g['cbet_eq'] or r < g['cbet_air']):
                return self._raise_to(legal, max(bb, g['size_small'] * pot))
            if street == 'river' and checked_through and opp <= 2 and r < g['river_stab']:
                return self._raise_to(legal, max(bb, 0.55 * pot))
            if opp == 1 and eq < 0.3 and r < g['bluff_freq']:
                return self._raise_to(legal, max(bb, g['size_small'] * pot))
            return ('check', None)
        bet_frac = to_call / max(1, pot - to_call)
        pot_odds = to_call / (pot + to_call)
        weight = {'flop': 1.0, 'turn': 1.1, 'river': 1.25}[street]
        bets = sum(1 for h in this if h[2] in ('bets', 'raises to'))
        eq_adj = eq * (1 - g['bet_discount'] * min(bet_frac, 1.5) * weight - (0.10 if bets > 1 else 0))
        if eq_adj > g['raise_eq'] and 'raise' in legal:
            return self._raise_to(legal, view['current_bet'] * 3)
        if i_checked and street != 'river' and bet_frac <= 0.45 and bets == 1 and 'raise' in legal \
                and eq > g['checkraise_eq'] and r < g['checkraise_freq']:
            return self._raise_to(legal, view['current_bet'] * 3.3)
        if eq_adj >= pot_odds + g['call_margin']:
            return ('call', None)
        return self._fold(legal)
