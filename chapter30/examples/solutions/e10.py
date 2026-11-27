from sampling_audit.core import load, rate
print(f'{rate([r for r in load("data/population.csv") if not r.covered]):.3f}')
