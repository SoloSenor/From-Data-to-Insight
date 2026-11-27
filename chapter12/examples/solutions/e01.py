import numpy as np

quantity = np.array([4, 2, 7], dtype=np.int64)
print(quantity.dtype.name, (quantity * 3).tolist())
