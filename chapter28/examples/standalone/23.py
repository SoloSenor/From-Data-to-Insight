from math import sqrt
from simulation_lab.core import exact
q = exact(1/6, 4)
print(f'{sqrt(q*(1-q)/20000):.6f}')
