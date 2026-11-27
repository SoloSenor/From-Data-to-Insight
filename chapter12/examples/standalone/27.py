import numpy as np

x = np.array([0.1 + 0.2, 0.301])
print((x == 0.3).tolist())
print(np.isclose(x, 0.3, rtol=0, atol=1e-9).tolist())
