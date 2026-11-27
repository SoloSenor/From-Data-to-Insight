import numpy as np

v = np.array([2, 3, 5])
print(v.shape, v.T.shape)
print(v[:, None].shape, v[None, :].shape)
