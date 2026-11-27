import csv
from ship_join.core import load
rows = csv.DictReader(load('data')['unmatched-shipments.csv'].splitlines())
print(sum(int(r['kg']) for r in rows))
