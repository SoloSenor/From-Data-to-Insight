from estimation_lab.core import Scenario, inspect
r, _ = inspect(Scenario('normal',5,10000,.95), 31)
print(r['covered'], f"{r['coverage']:.3f}")
