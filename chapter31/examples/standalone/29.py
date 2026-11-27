from estimation_lab.core import Scenario, inspect
r, _ = inspect(Scenario('shifted_exponential',80,10000,.95), 31)
print(f"{r['coverage']:.3f}", f"{r['theoretical_se']:.3f}")
