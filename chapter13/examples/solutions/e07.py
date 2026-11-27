import numpy as np

first = np.array([[1, 2], [3, 4]])
second = first + 10
print(np.stack([first, second], axis=-1).tolist())
