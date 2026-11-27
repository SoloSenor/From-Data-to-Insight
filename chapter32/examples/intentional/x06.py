import numpy as np
rng = np.random.default_rng(32)
print(rng.integers(2, size=(30, 1)).shape)
