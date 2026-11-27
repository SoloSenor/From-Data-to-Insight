import csv
from time_audit.core import load
rows = csv.DictReader(load('data')['audit.csv'].splitlines())
print([r['event_id'] for r in rows if r['late_local_day'] == '1'])
