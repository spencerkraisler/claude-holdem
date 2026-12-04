"""Learning loop.

    python -m holdem.learn ingest                 # sessions -> data/experience (decisions, lessons, stats, clone)
    python -m holdem.learn evolve --gens 20       # genetic algorithm, then a fresh-deck validation
    python -m holdem.learn all --gens 20          # both
"""
import argparse

from .experience import ingest
from .evolve import run


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['ingest', 'evolve', 'all'])
    ap.add_argument('--gens', type=int, default=20)
    ap.add_argument('--pop', type=int, default=12)
    ap.add_argument('--seeds', type=int, default=3, help='deck seeds per generation')
    ap.add_argument('--hands', type=int, default=30, help='hands per table rotation')
    ap.add_argument('--processes', type=int, default=2)
    ap.add_argument('--seed', type=int, default=0)
    a = ap.parse_args()
    if a.cmd in ('ingest', 'all'):
        ingest()
    if a.cmd in ('evolve', 'all'):
        run(gens=a.gens, pop_size=a.pop, seed=a.seed, seeds_per_gen=a.seeds, hands=a.hands,
            processes=a.processes)


if __name__ == '__main__':
    main()
