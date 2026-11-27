import numpy as np
from simulation_lab.core import simulate
rng = np.random.default_rng(2024)
for p in (0, 1):
    print(p, int(simulate(rng, p, 4, 10).sum()))
