from estimation_lab.core import Scenario, inspect
r, _ = inspect(Scenario('normal',16,10000,.95), 31)
print(f"{r['empirical_se']:.3f}", f"{r['theoretical_se']:.3f}")
