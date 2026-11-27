import numpy as np
from process_sim.model import SCENARIOS, draw_noise, simulate

noise = draw_noise()
a, b = [simulate(SCENARIOS[i], *noise) for i in (0, 3)]
print(np.allclose(b - a, 0.8, rtol=0, atol=1e-12))
