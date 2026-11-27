from by_shift.metrics import make_report, percent
from by_shift.source import read_batches

x = read_batches('data/batches.csv')
for frame in (x, x[x['shift'].notna()]):
    row = make_report(frame).loc['ALL']
    print(row['checked'], percent(row['item_rate']))
