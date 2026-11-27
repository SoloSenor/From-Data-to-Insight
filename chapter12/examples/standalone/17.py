import numpy as np

a = np.array([[1, 2], [3, 4], [5, 6]])
factor = np.array([10, 20, 30])[:, None]
print(factor.shape, (a * factor).tolist())
