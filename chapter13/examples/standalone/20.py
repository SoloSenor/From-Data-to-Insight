import numpy as np

print(np.broadcast_shapes((2, 3), (3,)))
print(np.broadcast_shapes((2, 3), (2, 1)))
print(np.broadcast_shapes((0, 3), (1, 3)))
