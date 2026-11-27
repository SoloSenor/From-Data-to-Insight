import numpy as np
x = np.array([[6, 6, 2], [1, 2, 3]])
print(round(np.any(x == 6, axis=1).mean(), 3))
print(round((x == 6).mean(), 3))
