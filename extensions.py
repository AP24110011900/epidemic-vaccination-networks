"""Extra experiments at 20% coverage: betweenness strategy and sensitivity to BETA and K."""
import csv
import random
from functools import lru_cache

import networkx as nx
import numpy as np

import epidemic_networks as m

KINDS = ["random", "small-world", "scale-free"]
STRATEGIES = ["random", "degree", "acquaintance", "betweenness"]
SETTINGS = [(0.06, 8), (0.03, 8), (0.10, 8), (0.06, 4), (0.06, 12)]  # (beta, k)
RUNS = 50


@lru_cache(maxsize=None)
def network(kind, k, seed):
    m.K = k
    return m.make_network(kind, seed)


@lru_cache(maxsize=None)
def ranking(kind, k, seed):
    # approximate betweenness from 300 sampled nodes, to keep it fast
    score = nx.betweenness_centrality(network(kind, k, seed), k=300, seed=seed)
    return sorted(score, key=score.get, reverse=True)


rows = []
for beta, k in SETTINGS:
    m.BETA = beta
    for kind in KINDS:
        for strategy in STRATEGIES:
            out = []
            for run in range(RUNS):
                rng = random.Random(run)
                G = network(kind, k, run % 5)
                if strategy == "betweenness":
                    vac = set(ranking(kind, k, run % 5)[: int(0.2 * len(G))])
                else:
                    vac = m.vaccinate(G, strategy, 0.2, rng)
                out.append(m.sir(G, vac, rng)[0])
            rows.append([beta, k, kind, strategy, round(float(np.mean(out)), 4)])
            print(*rows[-1], flush=True)

with open("sensitivity.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["beta", "k", "network", "strategy", "attack_rate"])
    w.writerows(rows)
