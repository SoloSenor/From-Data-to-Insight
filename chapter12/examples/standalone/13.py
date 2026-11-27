import numpy as np

money = np.array([[240000, 0], [800000, 0], [150000, 30000]])
print(money.sum(axis=0).tolist())
print(money.sum(axis=1).tolist())
