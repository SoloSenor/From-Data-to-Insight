from math import fsum, sqrt
x, p = [0, 1, 4], [0.5, 0.3, 0.2]
mu = fsum(a*b for a, b in zip(x, p))
var = fsum(w*(v-mu)**2 for v, w in zip(x, p))
print(f'{var:.3f}', f'{sqrt(var):.3f}')
