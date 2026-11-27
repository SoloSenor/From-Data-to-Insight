from sampling_audit.core import load, rate
rows = load('data/population.csv')
print(f'{rate([r for r in rows if r.covered]):.3f}', f'{rate(rows):.3f}')
