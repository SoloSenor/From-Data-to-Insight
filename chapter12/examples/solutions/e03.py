import numpy as np

rows = np.array([[4, 1], [2, 0], [7, 3]])
mask = (rows[:, 1] > 0) & (rows[:, 0] >= 5)
print(rows[mask].shape, rows[mask].tolist())
