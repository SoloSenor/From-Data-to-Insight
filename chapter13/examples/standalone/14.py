import numpy as np

values = np.array([8, 10, 12])
print(f'population std: {values.std():.3f}')
print(f'sample std: {values.std(ddof=1):.3f}')
