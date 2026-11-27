from design_lab.core import load
u = load('data/trial.csv')
print(sum(len(item[2]) for item in u.values()))
