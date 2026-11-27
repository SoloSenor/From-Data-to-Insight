from math import sqrt
from statistics import stdev
x = [2,4,6]
print(f'{stdev(x):.3f}', f'{stdev(x)/sqrt(len(x)):.3f}')
