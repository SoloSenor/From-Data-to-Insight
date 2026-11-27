import numpy as np

flat = np.arange(1, 7)
a = flat.reshape(-1, 3)
print(a.tolist())
print(a.T.tolist())
