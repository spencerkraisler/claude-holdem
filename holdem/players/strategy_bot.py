"""Offline opponent that follows the strategy distilled from Claude self-play.

See docs/STRATEGY.md for the reasoning behind each rule. The bot needs no network
and decides in well under a second. It is deliberately simple:

  preflop : position-dependent opening ranges, 3-bet/call/fold by hand tier
  postflop: Monte Carlo equity against each live opponent's likely range (read from
            their preflop actions), discounted when facing aggression, then
            bet/raise/call/fold thresholds
"""
import random

from ..cards import DECK, best_hand, rank_value
from .base import Player

rng = random.Random()

# ---------------------------------------------------------------- preflop ranges
def hand_code(cards):
    """['As','Kd'] -> 'AKo', ['7h','7c'] -> '77'."""
    a, b = sorted(cards, key=rank_value, reverse=True)
    if a[0] == b[0]:
        return a[0] + b[0]
    return a[0] + b[0] + ('s' if a[1] == b[1] else 'o')


def _expand(spec):
    """'22+, A2s+, KTo+' style shorthand -> set of hand codes."""
    order = '23456789TJQKA'
    out = set()
    for tok in [t.strip() for t in spec.split(',') if t.strip()]:
        plus = tok.endswith('+')
        tok = tok.rstrip('+')
        if len(tok) == 2:                      # pair
            start = order.index(tok[0])
            for r in order[start:] if plus else tok[0]:
                out.add(r + r)
        else:
            hi, lo, suit = tok[0], tok[1], tok[2]
            los = order[order.index(lo):order.index(hi)] if plus else lo
            for l in los:
                out.add(hi + l + suit)
    return out


# Tier 1: re-raise for value. Tier 2: open from anywhere, call raises.
# Opening ranges widen as position improves (5-6 handed).
TIER1 = _expand('TT+, AQs+, AKo')
TIER2 = _expand('77+, ATs+, KJs+, QJs, AJo+, KQo')
OPEN = {
    'UTG':  _expand('55+, A9s+, KTs+, QTs+, JTs, T9s, ATo+, KJo+'),
    'HJ':   _expand('44+, A7s+, K9s+, Q9s+, J9s+, T9s, 98s, ATo+, KJo+, QJo'),
    'CO':   _expand('22+, A2s+, K8s+, Q9s+, J9s+, T8s+, 97s+, 87s, 76s, A8o+, KTo+, QTo+, JTo'),
    'BTN':  _expand('22+, A2s+, K5s+, Q7s+, J7s+, T7s+, 96s+, 86s+, 75s+, 65s, 54s, A2o+, K9o+, Q9o+, J9o+, T9o, 98o'),
    'SB':   _expand('22+, A2s+, K7s+, Q8s+, J8s+, T8s+, 97s+, 87s, 76s, 65s, A5o+, K9o+, QTo+, JTo'),
    'BTN/SB': _expand('22+, A2s+, K2s+, Q5s+, J7s+, T7s+, 96s+, 85s+, 75s+, 64s+, 54s, A2o+, K7o+, Q9o+, J9o+, T8o+, 98o'),
}
DEFEND_BB = _expand('22+, A2s+, K5s+, Q7s+, J8s+, T7s+, 96s+, 86s+, 75s+, 65s, 54s, '
                    'A5o+, K9o+, Q9o+, J9o+, T9o, 98o')
JAM_4BET = _expand('QQ+, AKs, AKo')                  # facing a 4-bet: shove these, fold the rest

# Likely holdings of an opponent, judged from their preflop action (used for equity).
RANGE_OPEN = OPEN['HJ'] | OPEN['CO']
RANGE_CALL = DEFEND_BB | OPEN['CO']
RANGE_3BET = _expand('88+, ATs+, KTs+, QJs, AJo+, KQo, A5s, A4s')
RANGE_4BET = _expand('TT+, AQs+, AKo, A5s')


# ---------------------------------------------------------------- postflop equity
def equity(hole, board, opponents, sims=250):
    """Win probability against opponents' hands.

    opponents: an int (that many random hands) or a list with one entry per opponent,
    each a set of hand codes (their likely range) or None (any two cards).
    """
    ranges = [None] * opponents if isinstance(opponents, int) else list(opponents)
    deck = [c for c in DECK if c not in hole and c not in board]
    wins = 0.0
    for _ in range(sims):
        pool = deck[:]
        rng.shuffle(pool)
        hands = []
        for rg in ranges:
            pick = None
            if rg:
                for _try in range(40):          # rejection-sample a hand from the range
                    i, j = rng.sample(range(len(pool)), 2)
                    if hand_code([pool[i], pool[j]]) in rg:
                        pick = (i, j)
                        break
            if pick is None:
                pick = (0, 1)
            i, j = sorted(pick, reverse=True)
            hands.append([pool.pop(i), pool.pop(j)])
        b = board + pool[:5 - len(board)]
        me = best_hand(hole + b)
        best_opp = max(best_hand(h + b) for h in hands)
        if me > best_opp:
            wins += 1
        elif me == best_opp:
            wins += 0.5
    return wins / sims


def opponent_range(name, hist):
    """Likely range of `name` from this hand's preflop actions."""
    level, best = 0, None            # level = number of raises so far
    for street, who, verb, _ in hist:
        if street != 'preflop':
            break
        if verb == 'raises to':
            level += 1
            if who == name:
                best = RANGE_OPEN if level == 1 else RANGE_3BET if level == 2 else RANGE_4BET
        elif verb == 'calls' and who == name and best is None:
            best = RANGE_CALL if level <= 1 else RANGE_3BET
    return best


def hand_actions(view):
    """Parse this hand's public log into [(street, name, verb, amount)]."""
    lines = view['log']
    for i in range(len(lines) - 1, -1, -1):
        if lines[i].startswith('--- Hand'):
            lines = lines[i + 1:]
            break
    street, out = 'preflop', []
    for t in lines:
        low = t.lower()
        if low.startswith(('flop:', 'turn:', 'river:')):
            street = low.split(':')[0]
            continue
        for verb in (' raises to $', ' bets $', ' calls $', ' checks', ' folds'):
            if verb in t:
                name, _, rest = t.partition(verb)
                amt = int(rest.split()[0]) if rest and rest.split()[0].isdigit() else None
                out.append((street, name, verb.strip(' $'), amt))
                break
    return out


class StrategyBot(Player):
    """Tight-aggressive bot built from the self-play lessons in docs/STRATEGY.md."""
    kind = 'bot'

    open_bb = 2.67          # every Claude seat opened to ~2.7bb ($8 at $1/$3)
    threebet_ip = 3.0       # 3-bet sizes, multiple of the open
    threebet_oop = 3.6
    squeeze_mult = 4.0      # squeeze: 4x the open + 1x per caller
    light_4bet = 0.30       # how often to 4-bet a blocker hand vs a wide 3-bettor in position
    max_light_4bets = 2     # session 2: light-4-bet the same player at most twice
    value_eq = 0.56         # equity (vs likely ranges) to bet for value
    raise_eq = 0.72         # equity to raise a bet for value
    checkraise_eq = 0.42    # equity (draws / top pair) to check-raise a small bet
    cbet_eq = 0.33          # minimum equity for a small c-bet heads-up
    river_stab = 0.45       # stab frequency when the aggressor checked back the turn

    def __init__(self, name, seed=None):
        super().__init__(name)
        self.rng = random.Random(seed)
        self.last_reason = ''
        self.light_4bets = {}           # opponent name -> light 4-bets made against them

    def decide(self, view):
        me = view['players'][view['seat']]
        legal = view['legal']
        hist = hand_actions(view)
        self._eq = None
        if view['street'] == 'preflop':
            action = self._preflop(view, me, legal, hist)
            self.last_reason = f"{hand_code(me['cards'])} from {me['position']}: preflop chart says {action[0]}"
        else:
            action = self._postflop(view, me, legal, hist)
            self.last_reason = f"estimated equity {self._eq:.0%} against {self._opp} opponent(s): {action[0]}"
        return action

    # -------------------------------------------------------------- preflop
    def _preflop(self, view, me, legal, hist):
        code = hand_code(me['cards'])
        bb, pos = view['bb'], me['position']
        raises = [h for h in hist if h[2] == 'raises to']
        callers_after_raise = 0
        if raises:
            last = max(i for i, h in enumerate(hist) if h[2] == 'raises to')
            callers_after_raise = sum(1 for h in hist[last + 1:] if h[2] == 'calls')
        limpers = sum(1 for h in hist if h[2] == 'calls') if not raises else 0
        blocker = code[0] in 'AK' and code not in TIER2

        if not raises:                                   # unopened or limped pot
            if pos == 'BB' and 'check' in legal:
                if code in TIER2 and 'raise' in legal:
                    return self._raise_to(legal, bb * (3 + limpers))
                return ('check', None)
            # lesson: raise or fold, never open-limp (SB included)
            if code in OPEN.get(pos, OPEN['CO']) and 'raise' in legal:
                return self._raise_to(legal, bb * (self.open_bb + limpers))
            return self._fold(legal)

        cur = view['current_bet']
        in_position = pos in ('BTN', 'CO', 'BTN/SB')
        call_frac = legal.get('call', 0) / max(1, me['stack'] + me['bet'])
        if len(raises) == 1:                             # facing an open
            # session 2: squeezes got called by pairs, so squeeze for value only
            if callers_after_raise and 'raise' in legal and code in TIER1:
                return self._raise_to(legal, cur * (self.squeeze_mult + callers_after_raise))
            if code in TIER1 and 'raise' in legal:
                return self._raise_to(legal, cur * (self.threebet_ip if in_position else self.threebet_oop))
            if code in TIER2:
                return ('call', None)
            if pos == 'BB' and code in DEFEND_BB and cur <= 3.5 * bb:
                return ('call', None)
            if in_position and code in OPEN['CO'] and cur <= 3 * bb and not callers_after_raise:
                return ('call', None)
            return self._fold(legal)
        if len(raises) >= 3:
            # session 2: facing a 4-bet or a 5-bet shove, jam or fold; never flat a dominated hand
            if code in JAM_4BET:
                return ('allin', None) if 'raise' in legal else ('call', None)
            return self._fold(legal)
        # facing a 3-bet
        three_bettor = raises[-1][1]
        if code in JAM_4BET and 'raise' in legal:
            return self._raise_to(legal, cur * 2.4)
        if in_position and blocker and 'raise' in legal and self.rng.random() < self.light_4bet \
                and self.light_4bets.get(three_bettor, 0) < self.max_light_4bets:
            self.light_4bets[three_bettor] = self.light_4bets.get(three_bettor, 0) + 1
            return self._raise_to(legal, cur * 2.4)      # light 4-bet with an A/K blocker
        if code in TIER1 and call_frac < 0.35:
            return ('call', None)
        if code in TIER2 and in_position and call_frac < 0.15:
            return ('call', None)
        return self._fold(legal)

    # -------------------------------------------------------------- postflop
    def _postflop(self, view, me, legal, hist):
        name = me['name']
        live = [p for p in view['players'] if not p['folded'] and p['seat'] != me['seat']]
        opp = max(1, len(live))
        # session 2: equity against random hands overrated board-heavy holdings
        # (77 on A-A-A shoved into TT), so weigh each opponent's likely range
        ranges = [opponent_range(p['name'], hist) for p in live] or [None]
        eq = equity(me['cards'], view['board'], ranges)
        self._eq, self._opp = eq, opp
        pot, to_call, street = view['pot'], view['to_call'], view['street']
        r = self.rng.random()
        pf_raises = [h for h in hist if h[0] == 'preflop' and h[2] == 'raises to']
        i_was_aggressor = bool(pf_raises) and pf_raises[-1][1] == name
        this_street = [h for h in hist if h[0] == street]
        i_checked = any(h[1] == name and h[2] == 'checks' for h in this_street)
        prev = {'turn': 'flop', 'river': 'turn'}.get(street)
        prev_checked_through = prev and not any(h[0] == prev and h[2] in ('bets', 'raises to') for h in hist)

        if to_call == 0:
            if 'raise' not in legal:
                return ('check', None)
            if eq > self.value_eq:
                # session 2: callers pay off 40-60% pot but fold pairs to jams
                size = 0.5 if street == 'river' else (0.66 if eq > 0.75 else 0.5)
                return self._raise_to(legal, max(view['bb'], size * pot))
            # lesson: c-bet with equity or as a small stab heads-up, not with pure air into raisers
            if street == 'flop' and i_was_aggressor and opp == 1 and eq > self.cbet_eq:
                return self._raise_to(legal, max(view['bb'], 0.33 * pot))
            # lesson: when the turn checks through, the field is capped; stab the river
            if street == 'river' and prev_checked_through and opp <= 2 and r < self.river_stab:
                return self._raise_to(legal, max(view['bb'], 0.55 * pot))
            return ('check', None)

        bet_frac = to_call / max(1, pot - to_call)
        pot_odds = to_call / (pot + to_call)
        weight = {'flop': 1.0, 'turn': 1.1, 'river': 1.25}[street]
        bets_this_street = sum(1 for h in this_street if h[2] in ('bets', 'raises to'))
        # lesson: rare aggression (raises, river leads) is usually strong
        discount = 0.18 * min(bet_frac, 1.5) * weight + (0.10 if bets_this_street > 1 else 0)
        eq_adj = eq * (1 - discount)
        if eq_adj > self.raise_eq and 'raise' in legal:
            return self._raise_to(legal, view['current_bet'] * 3)
        # lesson: check-raise small c-bets with equity (draws, top pair)
        if i_checked and street != 'river' and bet_frac <= 0.45 and bets_this_street == 1 \
                and eq > self.checkraise_eq and 'raise' in legal and r < 0.6:
            return self._raise_to(legal, view['current_bet'] * 3.3)
        # lesson: only call the flop if the hand can keep calling (no call-then-fold lines)
        margin = 0.08 if street == 'flop' and opp == 1 else 0.04
        if eq_adj >= pot_odds + margin:
            return ('call', None)
        return self._fold(legal)

    @staticmethod
    def _fold(legal):
        return ('check', None) if 'check' in legal else ('fold', None)

    def _raise_to(self, legal, target):
        lo, hi = legal['raise']
        t = int(round(max(lo, min(hi, target))))
        if t > 0.8 * hi:        # committing nearly all of the stack anyway: just shove
            t = hi
        return ('raise', t)
