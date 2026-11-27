import numpy as np

x = np.arange(6)
a = x.reshape(2, -1)
b = a.copy()
b[0, 0] = 99
print(a.tolist(), b.tolist())
print(np.shares_memory(x, a), np.shares_memory(a, b))
