from design_lab.core import load, audit
r = audit(load('data/trial.csv'))
print(len(r['blocks']), r['units'], r['readings'])
