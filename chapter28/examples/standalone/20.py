import numpy as np
x = np.array([1, 0, 0, 1, 1, 0])
print(np.round(np.cumsum(x) / np.arange(1, x.size+1), 3).tolist())
