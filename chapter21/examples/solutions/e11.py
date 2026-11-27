import csv
from time_audit.core import load
rows = csv.DictReader(load('data')['audit.csv'].splitlines())
print(next(r['status'] for r in rows if r['event_id'] == 'E10'))
