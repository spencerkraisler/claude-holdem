"""Duplicate tournaments: the luck-reduced way to compare strategies.

Each deck seed is played once per seat rotation. With k entrants at a k-seat table, every
entrant plays every seat with every deck, so card luck largely cancels. Results are in
bb/100 with a standard error computed across deck seeds.

An entrant is a picklable spec:
    ('genome', genome_dict, label)   a GenomeBot
    ('v2', None, label)              the hand-written StrategyBot v2
"""
import math
import random
from multiprocessing import Pool

from ..engine import Table, IllegalAction
from ..players.base import clamp_action
from ..players.strategy_bot import StrategyBot
from .genome import GenomeBot


def make_player(spec, name, seed, sims):
    kind, genome, label = spec
    if kind == 'v2':
        p = StrategyBot(name, seed=seed)
    else:
        p = GenomeBot(name, genome, seed=seed, sims=sims, label=label)
    return p


def _set_sims(sims):
    from ..players import strategy_bot
    strategy_bot.DEFAULT_SIMS = sims


def play_rotation(entrants, deck_seed, rotation, hands, sims=80, stack=300):
    """One table: seat i gets entrant (i + rotation) % k. Returns net bb per entrant index."""
    k = len(entrants)
    seat_of = [(i + rotation) % k for i in range(k)]          # seat -> entrant
    players = [make_player(entrants[e], f'P{s}', deck_seed * 31 + s, sims) for s, e in enumerate(seat_of)]
    t = Table([p.name for p in players], stack, 1, 3, seed=deck_seed)
    for _ in range(hands):
        t.start_hand()
        while not t.hand_over:
            s = t.to_act
            v = t.view(s, log_hands=1)
            try:
                a = clamp_action(v, *players[s].decide(v))
                t.act(s, *a)
            except IllegalAction:
                t.act(s, *clamp_action(v, 'check', None))
    out = [0.0] * k
    for s, e in enumerate(seat_of):
        out[e] += t.net(s) / t.bb
    return out


def _job(args):
    return args[1], play_rotation(*args)


def duplicate_match(entrants, seeds, hands=40, sims=80, processes=2, rotations=None):
    """Play every seed at every rotation. Returns per-entrant dict(mean bb/100, se, n_hands)."""
    k = len(entrants)
    rots = range(k) if rotations is None else rotations
    jobs = [(entrants, sd, r, hands, sims) for sd in seeds for r in rots]
    per_seed = {sd: [0.0] * k for sd in seeds}
    if processes > 1:
        with Pool(processes) as pool:
            results = pool.map(_job, jobs)
    else:
        results = [_job(j) for j in jobs]
    for sd, net in results:
        for e in range(k):
            per_seed[sd][e] += net[e]
    n_rot = len(list(rots))
    hands_per_seed = hands * n_rot
    stats = []
    for e in range(k):
        xs = [per_seed[sd][e] / hands_per_seed * 100 for sd in seeds]     # bb/100 per seed
        m = sum(xs) / len(xs)
        var = sum((x - m) ** 2 for x in xs) / max(1, len(xs) - 1)
        stats.append({'label': entrants[e][2], 'bb100': m, 'se': math.sqrt(var / len(xs)),
                      'hands': hands_per_seed * len(seeds)})
    return stats


def head_to_head(a, b, seeds, hands=40, sims=80, processes=2, others=()):
    """Compare two specs in the same duplicate games. 3 seats each (or with `others` filling seats).
    Returns (diff bb/100 of a minus b, standard error of the difference)."""
    entrants = [a, b, a, b, a, b] if not others else [a, b] + list(others)
    k = len(entrants)
    jobs = [(entrants, sd, r, hands, sims) for sd in seeds for r in range(k)]
    with Pool(processes) as pool:
        results = pool.map(_job, jobs)
    diff = {sd: 0.0 for sd in seeds}
    na = entrants.count(a)
    nb = entrants.count(b)
    for sd, net in results:
        sa = sum(net[e] for e in range(k) if entrants[e] is a) / na
        sb = sum(net[e] for e in range(k) if entrants[e] is b) / nb
        diff[sd] += (sa - sb)
    xs = [diff[sd] / (hands * k) * 100 for sd in seeds]
    m = sum(xs) / len(xs)
    var = sum((x - m) ** 2 for x in xs) / max(1, len(xs) - 1)
    return m, math.sqrt(var / len(xs))


def seeds(n, base=0):
    rng = random.Random(base)
    return [rng.randrange(1, 2 ** 40) for _ in range(n)]
