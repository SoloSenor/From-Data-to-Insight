import numpy as np

values = np.array([10, 11, 20, 21, 30, 31])
print(values.reshape(-1, 2)[:, 1].tolist())
