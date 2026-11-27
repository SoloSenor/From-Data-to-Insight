from random import Random
rng = Random(33)
print([rng.randrange(2) for _ in range(6)])
