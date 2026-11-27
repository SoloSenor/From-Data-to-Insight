import numpy as np
rng = np.random.default_rng(8)
print(rng.choice(['A', 'B'], 5, replace=True).tolist())
