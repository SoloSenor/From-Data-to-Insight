import numpy as np
a = np.random.default_rng(12).random(4)
b = np.random.default_rng(12).random(4)
print(np.array_equal(a, b))
