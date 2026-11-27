import numpy as np
rng = np.random.default_rng(12)
a, b = rng.random(4), rng.random(4)
ref = np.random.default_rng(12).random(8)
print(np.array_equal(np.r_[a, b], ref))
