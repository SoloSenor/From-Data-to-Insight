import csv
from time_audit.core import load
rows = csv.DictReader(load('data')['daily.csv'].splitlines())
for r in rows:
    print(r['day_local'], r['coverage'], r['event_count'], r['observed_kg'] or 'blank')
