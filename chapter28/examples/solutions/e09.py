from math import sqrt
q, n, hat = 0.5, 10000, 0.508
print(f'{(hat-q) / sqrt(q*(1-q)/n):+.2f}')
