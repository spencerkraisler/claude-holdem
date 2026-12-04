import json
import random

from holdem.cards import DECK, best_hand, best_hand_slow
from holdem.engine import Table
from holdem.learn import experience
from holdem.learn.arena import duplicate_match, play_rotation, seeds
from holdem.learn.genome import GENES, GenomeBot, PCT, crossover, default_genome, mutate, random_genome
from holdem.players.base import clamp_action


def test_fast_evaluator_matches_reference():
    rng = random.Random(3)
    for n in (5, 6, 7):
        for _ in range(4000):
            c = rng.sample(DECK, n)
            assert best_hand(c) == best_hand_slow(c)


def test_preflop_ranking_sane():
    assert PCT['AA'] == 0.0
    assert PCT['KK'] < PCT['AKs'] < PCT['72o']
    assert max(PCT.values()) < 1.0


def test_genome_ops_stay_in_bounds():
    rng = random.Random(1)
    g = random_genome(rng)
    for _ in range(50):
        g = mutate(crossover(g, default_genome(), rng), rng, rate=1.0, scale=0.5)
        for k, (lo, hi, _) in GENES.items():
            assert lo <= g[k] <= hi


def test_genome_bots_play_legally_and_conserve_chips():
    rng = random.Random(2)
    bots = [GenomeBot(f'b{i}', random_genome(rng), seed=i, sims=20) for i in range(6)]
    t = Table([b.name for b in bots], seed=4)
    for _ in range(30):
        t.start_hand()
        while not t.hand_over:
            s = t.to_act
            v = t.view(s, log_hands=1)
            t.act(s, *clamp_action(v, *bots[s].decide(v)))
    assert sum(t.stacks) == 300 * sum(t.buyins)


def test_duplicate_rotation_is_zero_sum_and_symmetric():
    g = default_genome()
    entrants = [('genome', g, f'g{i}') for i in range(6)]
    net = play_rotation(entrants, deck_seed=11, rotation=2, hands=10, sims=20)
    assert abs(sum(net)) < 1e-9
    res = duplicate_match(entrants, seeds(1), hands=8, sims=20, processes=1)
    assert abs(sum(r['bb100'] for r in res)) < 1e-6        # identical strategies, rotations sum to zero


def test_experience_parses_sessions(tmp_path, monkeypatch):
    t = Table(['A', 'B', 'C'], seed=5)
    bots = [GenomeBot(n, seed=i, sims=10) for i, n in enumerate('ABC')]
    for _ in range(6):
        t.start_hand()
        while not t.hand_over:
            s = t.to_act
            v = t.view(s, log_hands=1)
            t.act(s, *clamp_action(v, *bots[s].decide(v)))
    d = tmp_path / 'data' / 'sess'
    d.mkdir(parents=True)
    session = {'names': t.names, 'kinds': ['claude', 'bot', 'claude'], 'bb': 3, 'stack': 300,
               'buyins': t.buyins, 'stacks': t.stacks, 'history': t.history, 'actions': t.actions,
               'reasons': [{'hand': 1, 'seat': 0, 'street': 'preflop', 'why': 'test'}]}
    (d / 'session.json').write_text(json.dumps(session, default=str))
    (d / 'lessons_X.json').write_text(json.dumps([{'rule': '4', 'verdict': 'keep'}]))
    monkeypatch.setattr(experience, 'DATA', tmp_path / 'data')
    monkeypatch.setattr(experience, 'OUT', tmp_path / 'data' / 'experience')
    rows, lessons, stats, clone = experience.ingest()
    assert rows and lessons and 'claude' in stats
    assert all(r['code'] for r in rows)
    for k, (lo, hi, _) in GENES.items():
        assert lo <= clone[k] <= hi
