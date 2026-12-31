# Vaccination strategies for epidemics on networks

## Question
Does the best vaccination strategy depend on the structure of the contact network?

## Model
Discrete-time SIR on 2,000 nodes: random (G(n,m)), small-world (Watts-Strogatz, rewiring 0.1) and scale-free (Barabasi-Albert). Vaccination happens before the outbreak. Each outbreak starts with 10 infected people.

Strategies: random, highest degree, acquaintance, and approximate betweenness (in the extension experiments).

Baseline: infection probability 0.06, recovery probability 0.2, mean degree 8.

## Results
Share of the whole population ever infected, 20% vaccinated, baseline:

| Network | Random | Degree | Acquaintance | Betweenness |
|---|---|---|---|---|
| Random | 49% | 18% | 45% | 23% |
| Small-world | 10% | 4% | 9% | 6% |
| Scale-free | 48% | 1% | 16% | 1% |

![Attack rate against coverage](vaccination.png)

- Targeting by degree gave the lowest mean attack rate in every setting tested.
- The advantage was largest on scale-free networks.
- Acquaintance vaccination helped substantially on scale-free networks, but little on small-world ones.
- When transmission or mean degree was low, outbreaks were mostly small and differences between strategies shrank (except random vaccination on scale-free networks).

These baseline figures use 50 runs on 5 networks; the figure uses 100 runs on 10 networks, so numbers differ slightly. See `sensitivity.csv` for all settings.

## Limitations
Synthetic networks, a perfect vaccine, identical transmission and recovery for everyone, vaccination only before the outbreak, and approximate betweenness (300 sampled nodes).

## Reproduce
    pip install networkx numpy matplotlib
    python epidemic_networks.py
    python extensions.py

## References
- Cohen, Havlin and ben-Avraham (2003). Efficient immunization strategies for computer networks and populations. Physical Review Letters 91, 247901.
- Pastor-Satorras and Vespignani (2001). Epidemic spreading in scale-free networks. Physical Review Letters 86, 3200.

## Acknowledgement
Code and first draft of this README were produced with AI assistance (Claude).
