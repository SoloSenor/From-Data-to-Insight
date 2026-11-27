import numpy as np

print(np.arange(6).reshape(2, 3, order='F').tolist())
