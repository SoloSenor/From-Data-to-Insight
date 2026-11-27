import numpy as np
x = np.array([2,4,6])
print(f'{x.std(ddof=0)/3**.5:.3f}', f'{x.std(ddof=1)/3**.5:.3f}')
