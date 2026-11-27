import numpy as np
x = np.array([[6, 2, 6, 4], [1, 2, 3, 4], [6, 1, 3, 4]])
event = np.any(x == 6, axis=1)
print(event.astype(int).tolist())
