from sampling_audit.core import load, rate
print(f'{rate(load("data/population.csv")):.3f}')
