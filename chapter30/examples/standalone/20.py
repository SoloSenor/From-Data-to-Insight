from sampling_audit.core import load, rate
rows = [r for r in load('data/population.csv') if r.responded]
x = rows*10
print(len(x), len({r.unit_id for r in x}), f'{rate(x):.3f}')
