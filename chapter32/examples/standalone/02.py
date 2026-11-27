import numpy as np
rng = np.random.default_rng(32)
x = np.array([2, 4, 6])
print(x[rng.integers(len(x), size=len(x))].tolist())
