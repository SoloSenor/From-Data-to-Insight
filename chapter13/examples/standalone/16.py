import numpy as np

passed = np.array([1, 1])
seen = np.array([1, 3])
print(f'equal group weight: {(passed / seen).mean():.1%}')
print(f'equal reading weight: {passed.sum() / seen.sum():.1%}')
