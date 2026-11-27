import numpy as np
x = np.array([[1, 1], [0, 0], [0, 1]])
flags = x.any(axis=1)
print(int(flags.sum()), flags.size, f'{flags.mean():.6f}')
