from by_shift.metrics import mark_batches
from by_shift.source import read_batches

x = mark_batches(read_batches('data/batches.csv'))
for mask in (x['checked'].eq(0).fillna(False), x['checked'].isna()):
    print(x.loc[mask, 'batch'].tolist(), x.loc[mask, 'rate'].isna().all())
