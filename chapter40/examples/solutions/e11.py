import csv
with open('outputs/test-predictions.csv',newline='') as f:
    print([r['batch'] for r in csv.DictReader(f) if r['line']=='C'])
