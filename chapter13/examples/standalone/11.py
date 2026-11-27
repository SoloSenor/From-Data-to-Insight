import numpy as np

cube = np.ones((2, 3, 4), dtype=int)
print(cube.sum(axis=(0, 2)).tolist())
print(cube.sum(axis=-1).shape)
