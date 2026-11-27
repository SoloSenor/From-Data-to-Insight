from design_lab.core import load, audit
r = audit(load('data/trial.csv'))
print(r['crude_unit_difference'] == r['equal_block_difference'])
