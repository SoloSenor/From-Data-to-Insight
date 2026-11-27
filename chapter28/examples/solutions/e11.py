from simulation_lab.core import exact
p = 1e-20
print(f'direct={1-(1-p)**4:.1e}, stable={exact(p, 4):.1e}')
