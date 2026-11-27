from math import isclose
from simulation_lab.core import exact
p = 0.25
print(isclose(exact(p, 1), p))
