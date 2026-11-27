from design_lab.core import load, audit
r = audit(load('data/trial.csv'))
print(r['naive_reading_difference'], r['crude_unit_difference'])
