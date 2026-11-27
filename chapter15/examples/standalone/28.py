from by_shift.metrics import make_report
from by_shift.source import read_batches

df = read_batches('data/batches.csv')
report = make_report(df)
parts = report.drop(index='ALL')
print('rows:', parts['rows'].sum(), report.loc['ALL', 'rows'], len(df))
print('checked:', parts['checked'].sum(), report.loc['ALL', 'checked'])
