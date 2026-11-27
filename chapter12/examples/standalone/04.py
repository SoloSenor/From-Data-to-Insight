import numpy as np

x = np.array([2, 1, 5])
print(x.shape, x[None, :].shape, x[:, None].shape)
print(np.array(7).shape, np.empty((0, 2)).shape)
