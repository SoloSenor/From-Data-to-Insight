import numpy as np
from simulation_lab.core import exact, simulate
q = exact(1/6, 4)
hat = simulate(np.random.default_rng(2024), 1/6, 4, 20000).mean()
print(f'exact={q:.6f}, delta={hat-q:+.6f}')
