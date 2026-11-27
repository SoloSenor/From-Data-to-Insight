from design_lab.core import load, audit
b = audit(load('data/observational.csv'))['blocks'][0]
print(b['control_units'], b['treated_units'])
