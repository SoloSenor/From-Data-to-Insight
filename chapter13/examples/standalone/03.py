import numpy as np

error = np.array([-3, -2, 0, 2, 3])
inside = (error >= -2) & (error <= 2)
print(inside.tolist())
print(error[inside].tolist())
