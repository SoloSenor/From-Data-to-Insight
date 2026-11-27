from design_lab.core import load, audit
r = audit(load('data/trial.csv'))
print(f"Pairs: {len(r['blocks'])}; batches: {r['units']}; readings: {r['readings']}")
print(f"Treated minus control: {r['equal_block_difference']:.1f}")
