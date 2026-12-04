"""No-Limit Texas Hold'em table engine for 2-10 players.

Handles blinds, betting rounds, minimum raises, all-ins, side pots and split pots.
Players are referred to by seat index 0..n-1.

Typical loop:
    t = Table(['You', 'A', 'B'])
    t.start_hand()
    while not t.hand_over:
        seat = t.to_act
        kind, amount = some_player.decide(t.view(seat))
        t.act(seat, kind, amount)
"""
import random

from .cards import DECK, pretty, best_hand, hand_name

STREETS = ['preflop', 'flop', 'turn', 'river']


class IllegalAction(ValueError):
    pass


class Table:
    def __init__(self, names, stack=300, sb=1, bb=3, rebuy=True, seed=None):
        if not 2 <= len(names) <= 10:
            raise ValueError('Need 2 to 10 players.')
        self.names = list(names)
        self.n = len(names)
        self.start_stack, self.sb, self.bb = stack, sb, bb
        self.rebuy = rebuy
        self.rng = random.Random(seed) if seed is not None else random.SystemRandom()
        self.stacks = [stack] * self.n
        self.buyins = [1] * self.n
        self.button = self.n - 1          # moves to seat 0 on the first hand
        self.hand_no = 0
        self.hand_over = True
        self.events = []                  # public log: dicts with 'hand' and 'text'
        self.history = []                 # one record per finished hand (includes all hole cards)
        self.actions = []                 # every action, for statistics

    # ------------------------------------------------------------------ helpers
    def _next(self, i):
        return (i + 1) % self.n

    def _log(self, text):
        self.events.append({'hand': self.hand_no, 'text': text})

    def in_hand(self):
        return [p for p in range(self.n) if p not in self.folded and p in self.dealt]

    def _can_act(self, p):
        return p in self.dealt and p not in self.folded and self.stacks[p] > 0

    def pot(self):
        return sum(self.contrib)

    def position_names(self):
        """Seat -> position label, e.g. BTN, SB, BB, UTG, HJ, CO."""
        order = []
        p = self.button
        for _ in range(self.n):
            if p in self.dealt:
                order.append(p)
            p = self._next(p)
        k = len(order)
        if k == 2:
            labels = ['BTN/SB', 'BB']
        else:
            tail = {3: [], 4: ['UTG'], 5: ['UTG', 'CO'], 6: ['UTG', 'HJ', 'CO']}.get(
                k, ['UTG'] + [f'MP{i}' for i in range(1, k - 5)] + ['LJ', 'HJ', 'CO'])
            labels = ['BTN', 'SB', 'BB'] + tail
        return dict(zip(order, labels))

    # ------------------------------------------------------------------ hand flow
    def start_hand(self):
        if not self.hand_over:
            raise IllegalAction('Current hand is not finished.')
        for p in range(self.n):
            if self.stacks[p] <= 0 and self.rebuy:
                self.stacks[p] = self.start_stack
                self.buyins[p] += 1
                self._log(f'{self.names[p]} rebuys for ${self.start_stack}.')
        self.dealt = [p for p in range(self.n) if self.stacks[p] > 0]
        if len(self.dealt) < 2:
            raise IllegalAction('Not enough players with chips.')
        self.hand_no += 1
        self.button = self._next(self.button)
        while self.button not in self.dealt:
            self.button = self._next(self.button)
        deck = DECK[:]
        self.rng.shuffle(deck)
        self.deck = deck
        self.hole = {p: [deck.pop(), deck.pop()] for p in self.dealt}
        self.board = []
        self.street = 'preflop'
        self.contrib = [0] * self.n
        self.street_bet = [0] * self.n
        self.folded = set()
        self.shown = {}
        self.hand_start_stacks = list(self.stacks)
        self.positions = self.position_names()
        self.hand_over = False
        self.result = None

        if len(self.dealt) == 2:            # heads-up: button posts the small blind
            sb_seat = self.button
        else:
            sb_seat = self._seat_after(self.button)
        bb_seat = self._seat_after(sb_seat)
        self._log(f'--- Hand {self.hand_no} --- button: {self.names[self.button]}')
        self._post(sb_seat, self.sb, 'small blind')
        self._post(bb_seat, self.bb, 'big blind')
        self.current_bet = max(self.street_bet)
        self.last_raise = self.bb
        self.acted = set()
        self.to_act = self._seat_after(bb_seat)
        self._settle(None)

    def _seat_after(self, p):
        q = self._next(p)
        while q not in self.dealt:
            q = self._next(q)
        return q

    def _post(self, p, amount, label):
        a = min(amount, self.stacks[p])
        self.stacks[p] -= a
        self.street_bet[p] += a
        self.contrib[p] += a
        self._log(f'{self.names[p]} posts {label} ${a}')

    def legal(self, p):
        """Legal options for seat p: dict with keys check / fold / call / raise=(min,max)."""
        if self.hand_over or p != self.to_act:
            return {}
        stack = self.stacks[p]
        to_call = max(0, self.current_bet - self.street_bet[p])
        opts = {}
        if to_call == 0:
            opts['check'] = True
        else:
            opts['fold'] = True
            opts['call'] = min(to_call, stack)
        others = any(self._can_act(q) for q in self.in_hand() if q != p)
        reopened = p not in self.acted      # False only after an incomplete all-in raise
        if stack > to_call and others and reopened:
            hi = self.street_bet[p] + stack
            lo = self.current_bet + self.last_raise if self.current_bet > 0 else self.bb
            opts['raise'] = (min(lo, hi), hi)
        return opts

    def act(self, p, kind, amount=None):
        """kind: fold | check | call | bet | raise | allin. amount = total for this street."""
        if self.hand_over:
            raise IllegalAction('No hand in progress.')
        if p != self.to_act:
            raise IllegalAction(f'Not your turn; {self.names[self.to_act]} is to act.')
        opts = self.legal(p)
        to_call = max(0, self.current_bet - self.street_bet[p])
        if kind == 'allin' and 'raise' not in opts:
            kind = 'call' if to_call > 0 else 'check'
        if kind == 'bet' and self.current_bet > 0:
            kind = 'raise'
        record = {'hand': self.hand_no, 'seat': p, 'pos': self.positions[p], 'street': self.street,
                  'kind': kind, 'to_call': to_call, 'pot': self.pot()}
        name = self.names[p]
        if kind == 'fold':
            if 'fold' not in opts:
                raise IllegalAction('Nothing to call, so check instead of folding.')
            self.folded.add(p)
            self._log(f'{name} folds')
        elif kind == 'check':
            if 'check' not in opts:
                raise IllegalAction(f'Cannot check: ${to_call} to call.')
            self._log(f'{name} checks')
        elif kind == 'call':
            if 'call' not in opts:
                raise IllegalAction('Nothing to call; check instead.')
            a = opts['call']
            self._put(p, a)
            record['amount'] = a
            self._log(f'{name} calls ${a}' + (' (all-in)' if self.stacks[p] == 0 else ''))
        elif kind in ('bet', 'raise', 'allin'):
            if 'raise' not in opts:
                raise IllegalAction('Raising is not allowed here.')
            lo, hi = opts['raise']
            total = hi if kind == 'allin' else int(round(amount if amount is not None else -1))
            if not lo <= total <= hi:
                raise IllegalAction(f'Amount must be between ${lo} and ${hi} (your total for this street).')
            self._put(p, total - self.street_bet[p])
            size = total - self.current_bet
            full = size >= self.last_raise
            if full:
                self.last_raise = size
            if full or self.current_bet == 0:
                # a full raise (or any opening bet) re-opens the betting to everyone
                self.acted = set()
            # else: an all-in raise smaller than a full raise. Players who already acted
            # may only call or fold (they stay in self.acted, see legal()).
            verb = 'bets' if self.current_bet == 0 else 'raises to'
            record['kind'] = 'bet' if self.current_bet == 0 else 'raise'
            record['amount'] = total
            self.current_bet = total
            self._log(f'{name} {verb} ${total}' + (' (all-in)' if self.stacks[p] == 0 else ''))
        else:
            raise IllegalAction(f'Unknown action "{kind}".')
        self.actions.append(record)
        self.acted.add(p)
        self._settle(p)

    def _put(self, p, a):
        self.stacks[p] -= a
        self.street_bet[p] += a
        self.contrib[p] += a

    def _round_done(self):
        for q in self.in_hand():
            if self.stacks[q] == 0:
                continue
            if q not in self.acted or self.street_bet[q] < self.current_bet:
                return False
        return True

    def _settle(self, last):
        live = self.in_hand()
        if len(live) == 1:
            return self._win_uncontested(live[0])
        if self._round_done():
            with_chips = [q for q in live if self.stacks[q] > 0]
            if self.street == 'river':
                return self._showdown()
            if len(with_chips) <= 1:
                return self._runout()
            return self._next_street()
        p = self.to_act if last is None else self._next(last)
        for _ in range(self.n):
            if self._can_act(p) and (p not in self.acted or self.street_bet[p] < self.current_bet):
                self.to_act = p
                return
            p = self._next(p)
        return self._runout()

    def _deal_street(self):
        self.street = STREETS[STREETS.index(self.street) + 1]
        self.deck.pop()  # burn
        self.board += [self.deck.pop() for _ in range(3 if self.street == 'flop' else 1)]
        self._log(f'{self.street.capitalize()}: {pretty(self.board)}  (pot ${self.pot()})')

    def _next_street(self):
        self._deal_street()
        self.street_bet = [0] * self.n
        self.current_bet = 0
        self.last_raise = self.bb
        self.acted = set()
        p = self._next(self.button)
        for _ in range(self.n):
            if self._can_act(p):
                self.to_act = p
                return
            p = self._next(p)

    def _runout(self):
        live = self.in_hand()
        for p in live:
            self.shown[p] = self.hole[p]
        self._log('All-in: ' + ', '.join(f'{self.names[p]} shows {pretty(self.hole[p])}' for p in live))
        while self.street != 'river':
            self._deal_street()
        self._showdown(already_shown=True)

    def _showdown(self, already_shown=False):
        live = self.in_hand()
        for p in live:
            self.shown[p] = self.hole[p]
        if not already_shown:
            self._log('Showdown: ' + ', '.join(f'{self.names[p]} {pretty(self.hole[p])}' for p in live))
        scores = {p: best_hand(self.hole[p] + self.board) for p in live}
        self._log(', '.join(f'{self.names[p]}: {hand_name(scores[p])}' for p in live))
        c = list(self.contrib)
        levels = sorted({c[p] for p in live if c[p] > 0})
        pots, prev = [], 0
        for level in levels:
            amount = sum(min(x, level) - min(x, prev) for x in c)
            pots.append([amount, [p for p in live if c[p] >= level]])
            prev = level
        pots[-1][0] += sum(x - min(x, prev) for x in c)    # dead money above the top live level
        order = []                                          # odd chips go left of the button first
        p = self._next(self.button)
        for _ in range(self.n):
            order.append(p)
            p = self._next(p)
        winners_all = []
        for i, (amount, eligible) in enumerate(pots):
            if len(eligible) == 1:
                self.stacks[eligible[0]] += amount
                if i > 0:
                    self._log(f'Uncalled ${amount} returned to {self.names[eligible[0]]}')
                else:
                    winners_all.append(eligible[0])
                    self._log(f'{self.names[eligible[0]]} wins ${amount}')
                continue
            best = max(scores[q] for q in eligible)
            winners = [q for q in order if q in eligible and scores[q] == best]
            share = amount // len(winners)
            for w in winners:
                self.stacks[w] += share
            self.stacks[winners[0]] += amount - share * len(winners)
            winners_all += winners
            label = 'main pot' if i == 0 else f'side pot {i}'
            if len(winners) == 1:
                self._log(f'{self.names[winners[0]]} wins the {label} (${amount}) with {hand_name(best)}')
            else:
                self._log(f'Split {label} (${amount}): ' + ', '.join(self.names[w] for w in winners))
        self._end_hand('showdown', sorted(set(winners_all)))

    def _win_uncontested(self, w):
        amount = self.pot()
        self.stacks[w] += amount
        self._log(f'{self.names[w]} wins ${amount}')
        self._end_hand('fold', [w])

    def _end_hand(self, how, winners):
        deltas = [self.stacks[p] - self.hand_start_stacks[p] for p in range(self.n)]
        self.result = {'how': how, 'winners': winners, 'deltas': deltas}
        self.history.append({
            'hand': self.hand_no, 'button': self.button, 'positions': self.positions,
            'hole': {p: self.hole[p] for p in self.dealt}, 'board': list(self.board),
            'shown': dict(self.shown), 'how': how, 'winners': winners, 'deltas': deltas,
        })
        self.hand_over = True
        self.to_act = None

    # ------------------------------------------------------------------ views
    def net(self, p):
        return self.stacks[p] - self.start_stack * self.buyins[p]

    def view(self, p, log_hands=1):
        """What seat p is allowed to see right now (JSON-serialisable)."""
        players = []
        for q in range(self.n):
            cards = None
            if self.hand_no > 0 and q in getattr(self, 'hole', {}):
                if q == p or q in self.shown:
                    cards = self.hole[q]
            players.append({
                'seat': q, 'name': self.names[q], 'stack': self.stacks[q],
                'bet': self.street_bet[q] if self.hand_no else 0,
                'in_pot': self.contrib[q] if self.hand_no else 0,
                'folded': self.hand_no > 0 and q in self.folded,
                'allin': self.hand_no > 0 and not self.hand_over and q in self.dealt
                         and q not in self.folded and self.stacks[q] == 0,
                'position': self.positions.get(q, '') if self.hand_no else '',
                'cards': cards, 'net': self.net(q),
            })
        opts = self.legal(p)
        legal = {}
        if opts:
            legal = {k: (list(v) if isinstance(v, tuple) else v) for k, v in opts.items()}
        first = self.hand_no - log_hands + 1
        return {
            'seat': p, 'hand_no': self.hand_no, 'hand_over': self.hand_over,
            'street': self.street if self.hand_no else None,
            'board': list(self.board) if self.hand_no else [],
            'pot': self.pot() if self.hand_no else 0,
            'current_bet': self.current_bet if self.hand_no else 0,
            'to_call': max(0, self.current_bet - self.street_bet[p]) if self.hand_no and not self.hand_over else 0,
            'button': self.button, 'to_act': self.to_act if self.hand_no else None,
            'sb': self.sb, 'bb': self.bb, 'players': players, 'legal': legal,
            'result': self.result,
            'log': [e['text'] for e in self.events if e['hand'] >= first],
        }
