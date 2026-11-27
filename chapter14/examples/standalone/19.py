import numpy as np

first = np.random.Generator(np.random.PCG64(14))
second = np.random.Generator(np.random.PCG64(14))
print(np.array_equal(first.integers(0, 100, 5), second.integers(0, 100, 5)))
