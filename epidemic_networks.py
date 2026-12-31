"""SIR epidemics on three network types, comparing vaccination strategies.
Run: pip install networkx numpy matplotlib && python epidemic_networks.py
"""
import csv
import random

import matplotlib.pyplot as plt
import networkx as nx
import numpy as np

N = 2000          # people
K = 8             # average contacts per person
BETA = 0.06       # infection probability per contact per day
GAMMA = 0.2       # recovery probability per day
SEEDS = 10        # initial infections
RUNS = 100        # repeats per setting
COVERAGE = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5]
STRATEGIES = ["random", "degree", "acquaintance"]


def make_network(kind, seed):
    if kind == "random":
        return nx.gnm_random_graph(N, N * K // 2, seed=seed)
    if kind == "small-world":
        return nx.watts_strogatz_graph(N, K, 0.1, seed=seed)
    return nx.barabasi_albert_graph(N, K // 2, seed=seed)  # scale-free


def vaccinate(G, strategy, fraction, rng):
    n = int(fraction * G.number_of_nodes())
    nodes = list(G.nodes)
    if strategy == "random":
        return set(rng.sample(nodes, n))
    if strategy == "degree":  # most connected first
        rng.shuffle(nodes)    # break ties randomly
        return set(sorted(nodes, key=G.degree, reverse=True)[:n])
    # acquaintance: pick a random person, vaccinate one of their friends
    chosen = set()
    while len(chosen) < n:
        friends = list(G[rng.choice(nodes)])
        if friends:
            chosen.add(rng.choice(friends))
    return chosen


def sir(G, vaccinated, rng):
    """Return (share of population ever infected, peak share infected)."""
    susceptible = set(G.nodes) - vaccinated
    infected = set(rng.sample(sorted(susceptible), SEEDS))
    susceptible -= infected
    total = peak = len(infected)
    while infected:
        new = set()
        for i in infected:
            for j in G[i]:
                if j in susceptible and rng.random() < BETA:
                    new.add(j)
                    susceptible.remove(j)
        recovered = {i for i in infected if rng.random() < GAMMA}
        infected = (infected - recovered) | new
        total += len(new)
        peak = max(peak, len(infected))
    return total / len(G), peak / len(G)


def main():
    kinds = ["random", "small-world", "scale-free"]
    rows = []
    for kind in kinds:
        for strategy in STRATEGIES:
            for cov in COVERAGE:
                results = []
                for run in range(RUNS):
                    rng = random.Random(run)
                    G = make_network(kind, run % 10)
                    results.append(sir(G, vaccinate(G, strategy, cov, rng), rng))
                r = np.array(results)
                mean = r.mean(axis=0)
                err = 1.96 * r.std(axis=0, ddof=1) / np.sqrt(RUNS)
                rows.append([kind, strategy, cov, mean[0], err[0], mean[1], err[1]])
            print("done:", kind, strategy)

    with open("results.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["network", "strategy", "coverage", "attack_rate",
                    "attack_ci95", "peak", "peak_ci95"])
        w.writerows(rows)

    fig, axes = plt.subplots(1, 3, figsize=(13, 4), sharey=True)
    for ax, kind in zip(axes, kinds):
        for strategy in STRATEGIES:
            d = [x for x in rows if x[0] == kind and x[1] == strategy]
            ax.errorbar([x[2] for x in d], [x[3] for x in d],
                        yerr=[x[4] for x in d], marker="o", label=strategy)
        ax.set_title(kind)
        ax.set_xlabel("fraction vaccinated")
    axes[0].set_ylabel("fraction of population infected")
    axes[0].legend()
    fig.tight_layout()
    fig.savefig("vaccination.png", dpi=200)


if __name__ == "__main__":
    main()
