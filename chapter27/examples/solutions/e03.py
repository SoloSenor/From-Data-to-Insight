from eda_report.analysis import read_monthly
x = read_monthly('data/monthly.csv')
for m, row in x[x.strength_n.isna()].iterrows():
    print(m, 'blank' if row.recorded else 'absent')
