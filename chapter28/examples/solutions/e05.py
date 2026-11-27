import numpy as np
rng = np.random.default_rng(77)
a, b = rng.random(3), rng.random(3)
print(np.array_equal(np.r_[a, b], np.random.default_rng(77).random(6)))
