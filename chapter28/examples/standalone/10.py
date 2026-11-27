import numpy as np
rng = np.random.default_rng(2024)
x = rng.integers(1, 7, size=1000)
print(int(x.min()), int(x.max()))
