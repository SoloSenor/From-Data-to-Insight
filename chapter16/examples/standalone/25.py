from sales_rel.metrics import make_report
from sales_rel.source import read_orders

report = make_report(read_orders('data/orders.csv'))
within = report.drop('ALL')['pearson'].mean()
print(f"overall: {report.loc['ALL', 'pearson']:.3f}")
print(f'mean within: {within:.3f}')
