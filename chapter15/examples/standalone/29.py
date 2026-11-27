from by_shift.metrics import make_report
from by_shift.source import read_batches

df = read_batches('data/batches.csv')
for cutoff in (80, 120, 150):
    row = make_report(df, min_checked=cutoff).loc['A']
    print(cutoff, row['flag'], f"{row['item_rate']:.2%}")
