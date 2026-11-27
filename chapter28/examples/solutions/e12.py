from math import isclose
from simulation_lab.core import exact, read_scenarios
rows = read_scenarios('data/scenarios.csv')
for name, (p, _, _) in sorted(rows.items()):
    print(name, isclose(exact(p, 1), p))
