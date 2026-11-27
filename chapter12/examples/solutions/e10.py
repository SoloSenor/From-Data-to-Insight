import numpy as np

q = np.array([4, 0, 8])
r = np.array([1, 0, 2])
share = np.full(q.shape, np.nan)
np.divide(r, q, out=share, where=q > 0)
print(share.tolist())
