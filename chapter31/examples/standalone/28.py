from estimation_lab.core import Scenario, inspect
r, _ = inspect(Scenario('shifted_exponential',5,10000,.95), 31)
print(f"{r['coverage']:.3f}", f"{r['coverage_mc_se']:.4f}")
