import numpy as np

x = np.array([[11, 12], [19, 23]])
print((x - np.array([10, 20])[:, None]).tolist())
