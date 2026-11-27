from math import sqrt
q = 0.5
for n in (1000, 4000):
    print(n, f'{sqrt(q*(1-q)/n):.6f}')
