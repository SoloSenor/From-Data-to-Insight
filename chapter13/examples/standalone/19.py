import numpy as np

base = np.array([100, 110])[:, None]
offsets = np.array([-2, 0, 2])[None, :]
print((base + offsets).tolist())
