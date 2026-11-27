import numpy as np
rng = np.random.default_rng(2024)
print(rng.integers(1, 7, size=6).tolist())
