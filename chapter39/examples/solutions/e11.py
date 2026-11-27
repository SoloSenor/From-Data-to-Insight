import csv
from collections import Counter
with open('outputs/test-predictions.csv',newline='') as f:
    c = Counter(q['batch'] for q in csv.DictReader(f))
print(sorted(set(c.values())))
