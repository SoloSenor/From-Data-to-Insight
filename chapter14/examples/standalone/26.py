import numpy as np
from process_sim.model import SCENARIOS, simulate, summarize

x = simulate(SCENARIOS[0], np.array([[1.0]]), np.array([[-1, 0, 0, 2]]))
print(np.round(x[0], 1).tolist())
print(summarize(x)[3:])
