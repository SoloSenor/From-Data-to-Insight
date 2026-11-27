import numpy as np

units = np.array([[2, 0], [1, 3]])
prices = np.array([120, 30])
print((units * prices).tolist())
print((units @ prices).tolist())
