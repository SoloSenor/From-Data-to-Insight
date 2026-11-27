import numpy as np

column = np.array([4, 2, 7])[:, None]
print(column.shape, column[1, 0])
