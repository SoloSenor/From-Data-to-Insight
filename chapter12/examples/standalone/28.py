import numpy as np

sold = np.array([2, 0, 5])
returned = np.array([0, 0, 1])
share = np.full(sold.shape, np.nan)
np.divide(returned, sold, out=share, where=sold > 0)
print(share.tolist())
