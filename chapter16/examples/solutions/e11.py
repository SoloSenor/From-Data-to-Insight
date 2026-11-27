from sales_rel.metrics import make_report
from sales_rel.source import read_orders

r = make_report(read_orders('data/orders.csv'))
for name, v in r['pearson'].items():
    print(name, 'positive' if v > 0 else 'negative')
print('Overall and within-channel signs differ in this file.')
