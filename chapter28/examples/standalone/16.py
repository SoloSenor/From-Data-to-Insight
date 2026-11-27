import numpy as np
u = np.random.default_rng(2024).random(6)
print((u < 0.25).astype(int).tolist())
