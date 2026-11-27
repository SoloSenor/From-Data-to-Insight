import csv
from statistics import mean
with open('outputs/predictions.csv', newline='') as f:
    e = [float(r['error_actual_minus_linear']) for r in csv.DictReader(f)]
print(f'{mean(e):.3f}')
