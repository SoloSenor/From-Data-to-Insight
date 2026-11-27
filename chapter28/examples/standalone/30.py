from simulation_lab.core import read_scenarios
rows = read_scenarios('data/scenarios.csv')
for name, (p, runs, snapshot) in sorted(rows.items()):
    print(name, f'{p:.3f}', runs, snapshot)
