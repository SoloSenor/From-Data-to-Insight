import numpy as np
from simulation_lab.core import simulate
for seed in np.random.SeedSequence(9).spawn(4):
    rng = np.random.Generator(np.random.PCG64(seed))
    print(f'{simulate(rng, 1/6, 4, 1000).mean():.3f}')
