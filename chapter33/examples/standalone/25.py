from design_lab.core import load, audit
print(audit(load('data/trial.csv'))['equal_block_difference'])
