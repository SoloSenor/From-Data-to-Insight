import numpy as np
from simulation_lab.core import exact, simulate
p = 0.00001
x = simulate(np.random.default_rng(2024), p, 1, 100)
print(int(x.sum()), f'{exact(p, 1):.5f}')
