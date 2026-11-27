import numpy as np

a, b = [np.random.Generator(np.random.PCG64(42)) for _ in range(2)]
print(np.array_equal(a.standard_normal(5), b.standard_normal(5)))
