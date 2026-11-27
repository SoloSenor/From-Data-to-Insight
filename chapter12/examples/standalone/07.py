import numpy as np

orders = np.array([[2, 0], [1, 0], [5, 1]])
print(orders[0, 0], orders[-1, 1])
print(orders[1].tolist(), orders[:, 0].tolist())
