from math import fsum
x, p = [0, 1, 4], [0.5, 0.3, 0.2]
print(f'{fsum(a*b for a, b in zip(x, p)):.3f}')
