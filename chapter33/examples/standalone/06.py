from design_lab.core import load, audit
r = audit(load('data/observational.csv'))
print([(b['block'], b['control_units'], b['treated_units']) for b in r['blocks']])
