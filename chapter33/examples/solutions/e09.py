from design_lab.core import load, audit
print([b['block'] for b in audit(load('data/trial.csv'))['blocks']])
