import numpy as np

a = np.random.default_rng(14)
b = np.random.default_rng(14)
parts = np.concatenate([a.standard_normal(2), a.standard_normal(3)])
print(np.array_equal(parts, b.standard_normal(5)))
