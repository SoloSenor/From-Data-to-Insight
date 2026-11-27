from bootstrap_lab.core import resample
for stat in ('mean', 'median'):
    print(stat, f'{resample([2,3,4,5,41], statistic=stat).std(ddof=1):.3f}')
