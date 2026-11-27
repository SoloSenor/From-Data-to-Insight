import numpy as np

rng = np.random.default_rng(32)
z = rng.standard_normal(5000)
x = 100 + 2 * z
print(f'{x.mean():.2f}', f'{x.std():.2f}')
