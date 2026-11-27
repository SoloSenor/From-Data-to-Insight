import numpy as np
from simulation_lab.core import simulate
hits = simulate(np.random.default_rng(2024), 1/6, 4, 20000)
print(f'{hits.mean():.6f}')
