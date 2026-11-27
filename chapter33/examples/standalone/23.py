from design_lab.core import load, audit
r = audit(load('data/trial.csv'))
print([b['difference'] for b in r['blocks']])
