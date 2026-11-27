import numpy as np

x, _, _, _ = np.linalg.lstsq(np.ones((3, 1)), [1, 4, 7], rcond=None)
print(f'{x[0]:.2f}')
