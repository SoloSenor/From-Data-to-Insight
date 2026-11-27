from math import sqrt
from statistics import pstdev
N, n = 3, 2
print(f'{pstdev([2,4,6])*sqrt((N-n)/(N-1))/sqrt(n):.3f}')
