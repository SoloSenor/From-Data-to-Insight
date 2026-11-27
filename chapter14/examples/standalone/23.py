import numpy as np

children = np.random.SeedSequence(1402).spawn(2)
for child in children:
    rng = np.random.Generator(np.random.PCG64(child))
    print(child.spawn_key, rng.standard_normal(3).shape)
