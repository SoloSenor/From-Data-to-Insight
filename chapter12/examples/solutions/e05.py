import numpy as np

rows = np.array([[2, 4], [5, 7]])
factor = np.array([2, 3])[:, None]
print((rows * factor).tolist())
