from estimation_lab.core import load
for s in load('data/scenarios.csv'):
    print(s.model, s.n, s.reps, f'{s.level:.0%}')
