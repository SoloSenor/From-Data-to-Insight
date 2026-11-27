from itertools import product
from statistics import mean
d = [1, 2, 3]
null = [abs(mean(a*b for a,b in zip(d,s))) for s in product((-1,1), repeat=3)]
print(sum(v >= abs(mean(d)) for v in null)/len(null))
