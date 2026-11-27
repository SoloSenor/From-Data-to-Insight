import numpy as np
rng = np.random.Generator(np.random.PCG64(2024))
print(type(rng.bit_generator).__name__, np.__version__)
