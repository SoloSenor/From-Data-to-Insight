import csv
with open('outputs/diagnostics.csv',newline='') as f:
    row = next(csv.DictReader(f))
print(row['batch'],round(float(row['residual']),3))
