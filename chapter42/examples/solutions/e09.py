import csv
from statistics import mean
with open('outputs/test-predictions.csv',newline='') as f:
    e=[float(r['observed_minus_prediction']) for r in csv.DictReader(f)]
print(f'{mean(map(abs,e)):.3f}')
