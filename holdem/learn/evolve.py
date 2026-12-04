"""Competitive genetic algorithm over strategy genomes.

Each generation, the population plays duplicate tournaments at 6-seat tables:
4 population members + 2 opponents drawn from a pool (the Claude clone, bot v2, and a hall of
fame of earlier champions). Fitness is bb/100 in those games. The best survive (elitism); the
rest are replaced by children made with crossover and mutation. Champions join the hall of fame,
so later generations must also beat earlier winners, which stops strategies chasing each other in
circles.

The population is seeded from: the default genome, the Claude clone, lesson-derived candidates
(data/experience/candidates.json, written from players' lessons), and random mutants.
"""
import json
import random
import time
from pathlib import Path

from .arena import duplicate_match, head_to_head, seeds as make_seeds
from .genome import GENES, clip, crossover, default_genome, mutate

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / 'data' / 'experience'
RUNS = ROOT / 'data' / 'evolution'


def load_candidates():
    p = EXP / 'candidates.json'
    if not p.exists():
        return []
    base = default_genome()
    out = []
    for c in json.loads(p.read_text()):
        g = dict(base)
        g.update(c.get('changes', {}))
        out.append((c['name'], clip(g)))
    return out


def evolve(gens=20, pop_size=12, seeds_per_gen=3, hands=30, sims=60, processes=2, rounds=2,
           elite=3, seed=0, log=print):
    rng = random.Random(seed)
    stats = json.loads((EXP / 'stats.json').read_text())
    clone = clip(stats['claude_clone_genome'])
    pool = [('genome', clone, 'claude_clone'), ('v2', None, 'bot_v2')]
    pop = [('default', default_genome()), ('clone', clone)] + load_candidates()
    while len(pop) < pop_size:
        parent = rng.choice(pop[:max(2, len(pop))])[1]
        pop.append((f'mutant{len(pop)}', mutate(parent, rng, rate=0.5, scale=0.2)))
    pop = pop[:pop_size]
    hall = []
    history = []
    t0 = time.time()
    for gen in range(gens):
        gseeds = make_seeds(seeds_per_gen, base=seed * 1000 + gen)
        scores = {i: [] for i in range(len(pop))}
        for _ in range(rounds):
            order = list(range(len(pop)))
            rng.shuffle(order)
            for k in range(0, len(order), 4):
                group = order[k:k + 4]
                opp = rng.sample(pool + hall, 2) if len(pool + hall) >= 2 else pool
                entrants = [('genome', pop[i][1], pop[i][0]) for i in group] + list(opp)
                res = duplicate_match(entrants, gseeds, hands=hands, sims=sims, processes=processes)
                for j, i in enumerate(group):
                    scores[i].append(res[j]['bb100'])
        fit = {i: sum(v) / len(v) for i, v in scores.items()}
        ranked = sorted(fit, key=fit.get, reverse=True)
        best = pop[ranked[0]]
        history.append({'gen': gen, 'best': best[0], 'best_fit': round(fit[ranked[0]], 1),
                        'mean_fit': round(sum(fit.values()) / len(fit), 1)})
        log(f"gen {gen:2d}  best {fit[ranked[0]]:+7.1f} bb/100 ({best[0]})  "
            f"mean {history[-1]['mean_fit']:+7.1f}  [{time.time() - t0:.0f}s]")
        hall = (hall + [('genome', best[1], f'hof_g{gen}')])[-4:]
        survivors = [pop[i] for i in ranked[:elite]]
        parents = [pop[i] for i in ranked[:max(elite, len(pop) // 2)]]
        children = []
        while len(survivors) + len(children) < pop_size:
            a, b = rng.sample(parents, 2)
            child = mutate(crossover(a[1], b[1], rng), rng)
            children.append((f'g{gen + 1}c{len(children)}', child))
        pop = survivors + children
    finalists = pop[:elite] + [(h[2], h[1]) for h in hall]
    return finalists, hall, history, clone


def select(finalists, n_seeds=16, hands=30, sims=80, processes=2, seed=55):
    """Pick the champion on a SEPARATE set of decks: each finalist vs the default genome.
    (Picking by training fitness rewards genomes that were merely lucky.)"""
    s = make_seeds(n_seeds, base=seed)
    base = ('genome', default_genome(), 'default')
    scored = []
    for name, g in finalists:
        d, se = head_to_head(('genome', g, name), base, s, hands, sims, processes)
        scored.append((d, se, name, g))
    scored.sort(key=lambda x: -x[0])
    return scored


def validate(champion, clone, n_seeds=30, hands=40, sims=80, processes=2, seed=99):
    """Final test on fresh decks: champion vs bot v2, the default genome and the Claude clone."""
    s = make_seeds(n_seeds, base=seed)
    champ = ('genome', champion, 'champion')
    return {'vs_bot_v2': head_to_head(champ, ('v2', None, 'bot_v2'), s, hands, sims, processes),
            'vs_default': head_to_head(champ, ('genome', default_genome(), 'default'), s, hands, sims, processes),
            'vs_claude_clone': head_to_head(champ, ('genome', clone, 'claude_clone'), s, hands, sims, processes),
            'hands_each': n_seeds * 6 * hands}


def describe(genome, base=None):
    """Plain-English list of the biggest differences from a base genome."""
    base = base or default_genome()
    rows = []
    for k, (lo, hi, _) in GENES.items():
        d = (genome[k] - base[k]) / (hi - lo)
        if abs(d) >= 0.08:
            rows.append((abs(d), k, base[k], genome[k]))
    rows.sort(reverse=True)
    return [f'{k}: {b:.2f} -> {g:.2f}' for _, k, b, g in rows]


def run(gens=20, pop_size=12, seed=0, **kw):
    RUNS.mkdir(parents=True, exist_ok=True)
    finalists, hall, history, clone = evolve(gens=gens, pop_size=pop_size, seed=seed, **kw)
    print('selecting the champion on separate decks ...')
    scored = select(finalists, processes=kw.get('processes', 2))
    for d, se, n, _ in scored:
        print(f'   {n:14s} vs default {d:+7.1f} (se {se:.1f})')
    _, _, name, champion = scored[0]
    print('final test on fresh decks ...')
    val = validate(champion, clone, processes=kw.get('processes', 2))
    out = {'champion': champion, 'champion_name': name, 'history': history, 'validation': val,
           'selection': [{'name': n, 'vs_default': d, 'se': se} for d, se, n, _ in scored],
           'changes_vs_default': describe(champion), 'clone': clone,
           'time': time.strftime('%Y-%m-%d %H:%M')}
    path = RUNS / f"run_{time.strftime('%Y%m%d_%H%M%S')}.json"
    path.write_text(json.dumps(out, indent=1))
    for k in ('vs_bot_v2', 'vs_default', 'vs_claude_clone'):
        d, se = val[k]
        print(f'champion {k}: {d:+.1f} bb/100 (se {se:.1f})')
    print('saved', path)
    return out
