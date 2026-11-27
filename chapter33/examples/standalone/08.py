from design_lab.core import load, audit
r = audit(load('data/observational.csv'))
print([b['difference'] for b in r['blocks']])
