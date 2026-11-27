from itertools import islice
from contextlib import closing
from array_report.reporting import summarize_orders
from array_report.source import iter_orders_csv

with closing(iter_orders_csv('data/orders.csv')) as rows:
    groups = summarize_orders(islice(rows, 3))['groups']
print(groups['Stationery'])
