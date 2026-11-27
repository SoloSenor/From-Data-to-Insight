from design_lab.core import load, audit
r = audit(load('data/trial.csv'))
print(all((b['control_units'],b['treated_units'])==(1,1) for b in r['blocks']))
