import numpy as np

a = np.arange(6).reshape(2, 3)
print(np.shares_memory(a, a.ravel()))
print(np.shares_memory(a, a.T.ravel()))
print(np.shares_memory(a, a.flatten()))
