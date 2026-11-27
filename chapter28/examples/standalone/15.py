import numpy as np
rng = np.random.default_rng(2024)
x = rng.choice(['H', 'T'], size=20, p=[0.7, 0.3])
print(int((x == 'H').sum()))
