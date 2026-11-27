import numpy as np
x = np.array([[1, 0], [0, 0]])
print(x.any(axis=1).sum() / x.size)
