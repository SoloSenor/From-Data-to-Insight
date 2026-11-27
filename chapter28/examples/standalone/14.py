import numpy as np
children = np.random.SeedSequence(2024).spawn(2)
for child in children:
    rng = np.random.Generator(np.random.PCG64(child))
    print(child.spawn_key, int(rng.integers(0, 100)))
