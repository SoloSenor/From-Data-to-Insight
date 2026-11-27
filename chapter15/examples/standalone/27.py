from by_shift.metrics import mark_batches, percent
from by_shift.source import read_batches

marked = mark_batches(read_batches('data/batches.csv'))
for row in marked.loc[:3].itertuples(index=False):
    print(row.batch, percent(row.rate), percent(row.shift_rate),
          percent(row.gap))
