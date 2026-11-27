import csv
with open('outputs/predictions.csv',newline='') as f:
    for r in csv.DictReader(f):
        if float(r['actual']) < 70 <= float(r['linear']):
            print(r['batch'])
