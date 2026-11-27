import csv
with open('outputs/test-predictions.csv',newline='') as f:
    r = next(csv.DictReader(f))
print(r['batch'],r['day'])
