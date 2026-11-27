from statistics import stdev
from math import sqrt
x = [8, 10, 12, 14]
print(f'{stdev(x):.3f}', f'{stdev(x)/sqrt(len(x)):.3f}')
