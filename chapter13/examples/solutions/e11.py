import numpy as np

passed, observed = np.array([2, 1]), np.array([2, 4])
print(f'{passed.sum() / observed.sum():.1%}')
print(f'{(passed / observed).mean():.1%}')
