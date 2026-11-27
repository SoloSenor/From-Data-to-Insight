import numpy as np

rng = np.random.default_rng(27)
draws = rng.integers(1, 7, size=(2, 4))
print(draws.shape)
print(np.all((draws >= 1) & (draws <= 6)))
