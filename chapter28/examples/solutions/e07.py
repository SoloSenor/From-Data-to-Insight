import numpy as np
from simulation_lab.core import exact, simulate
q = exact(0.25, 4)
for seed in (10, 11):
    hat = simulate(np.random.default_rng(seed), 0.25, 4, 4000).mean()
    print(seed, f'{hat:.4f}', f'{hat-q:+.4f}')
