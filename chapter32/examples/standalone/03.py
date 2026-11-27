import numpy as np
x = np.array([2, 4, 6])
print(x.mean(), np.random.default_rng(32).permutation(x).mean())
