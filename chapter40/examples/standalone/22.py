from math import isnan
xs = [4.,float('nan'),6.]
print(len(xs),sum(isnan(x) for x in xs))
