import numpy as np

orders = np.array([[2, 0], [1, 0], [5, 1]])
print(orders[:, 0].shape, orders[:, :1].shape)
print(orders[:2, :1].tolist())
