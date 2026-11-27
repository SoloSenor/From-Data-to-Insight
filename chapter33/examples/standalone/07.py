from design_lab.core import load, audit
print(audit(load('data/observational.csv'))['crude_unit_difference'])
