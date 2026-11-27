from statistics import mean
from design_lab.core import load
print(mean(load('data/trial.csv')['B01'][2].values()))
