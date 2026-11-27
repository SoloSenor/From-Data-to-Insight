import csv
from collections import Counter
with open('outputs/block-comparison.csv', newline='') as f:
    print(sorted(Counter(r['design'] for r in csv.DictReader(f)).items()))
