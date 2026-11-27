from sales_rel.metrics import make_report
from sales_rel.source import read_orders

report = make_report(read_orders('data/orders.csv'))
for name, row in report.iterrows():
    print(f'{name}: sum={row.net_sum:.2f}, median={row.net_median:.2f}')
