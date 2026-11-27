from design_lab.core import load, audit
r = audit(load('data/trial.csv'))
print(r['equal_block_difference'] - r['naive_reading_difference'])
