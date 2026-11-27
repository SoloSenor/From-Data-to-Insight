from itertools import islice
from contextlib import closing
from pathlib import Path
from array_report.reporting import summarize_orders
from array_report.source import iter_orders_csv

with closing(iter_orders_csv(Path('data/orders.csv'))) as rows:
    report = summarize_orders(islice(rows, 3))
print(report['overall'])
