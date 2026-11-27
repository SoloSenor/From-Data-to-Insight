import numpy as np
rng = np.random.default_rng(32)
print(sorted(set(rng.choice(['day']*4, 20).tolist())))
