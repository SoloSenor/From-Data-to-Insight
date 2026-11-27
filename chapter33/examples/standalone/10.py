from design_lab.core import load, audit
print(audit(load('data/observational.csv'))['equal_block_difference'])
