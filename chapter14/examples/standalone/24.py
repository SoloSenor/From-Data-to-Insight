import numpy as np


def draw(rng, size):
    return rng.normal(loc=100.0, scale=1.0, size=size)


rng = np.random.default_rng(4)
first, second = draw(rng, 4), draw(rng, 4)
print(np.array_equal(first, second))
