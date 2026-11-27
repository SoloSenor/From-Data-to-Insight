"""Build an exact educational order report with NumPy int64 arrays."""
from contextlib import closing
import csv
from io import StringIO
import numpy as np
from .errors import DataContractError
from .source import iter_orders_csv
from .validation import validate_order

MAX_INT64 = int(np.iinfo(np.int64).max)


def summarize_orders(rows):
    """Consume validated rows and aggregate a bounded in-memory snapshot."""
    quantities, prices, returns, labels = [], [], [], []
    seen = set()
    for number, row in enumerate(rows, 1):
        validate_order(row, number)
        order_id = row['order_id']
        if order_id in seen:
            raise DataContractError('duplicate_order_id', number)
        seen.add(order_id)
        qty = row['quantity']
        price = row['unit_price_toman']
        if qty > MAX_INT64 or price > MAX_INT64 // qty:
            raise DataContractError('int64_line_limit', number)
        quantities.append(qty)
        prices.append(price)
        returns.append(row['returned_quantity'])
        labels.append(row['category'])

    q = np.array(quantities, dtype=np.int64)
    p = np.array(prices, dtype=np.int64)
    r = np.array(returns, dtype=np.int64)
    category = np.array(labels, dtype=str)
    gross = q * p
    returned = r * p
    retained = gross - returned
    # A conservative Python-int bound protects every nonnegative sum.
    if int(gross.max(initial=0)) * gross.size > MAX_INT64:
        raise DataContractError('int64_sum_bound')

    def totals(mask):
        return tuple(
            int(values.sum(dtype=np.int64, where=mask))
            for values in (gross, returned, retained)
        )

    groups = {}
    for label in np.unique(category):
        mask = category == label
        groups[str(label)] = (int(np.count_nonzero(mask)), *totals(mask))
    all_rows = np.ones(gross.shape, dtype=bool)
    return {'overall': (gross.size, *totals(all_rows)), 'groups': groups}


def run_report(path):
    """Close the source on success and on validation failure."""
    with closing(iter_orders_csv(path)) as rows:
        return summarize_orders(rows)


def format_report(report):
    """Format category labels as ASCII, including non-ASCII input labels."""
    buffer = StringIO()
    writer = csv.writer(buffer, lineterminator='\n')
    writer.writerow(('scope', 'orders', 'gross', 'returned', 'retained'))
    writer.writerow(('ALL', *report['overall']))
    for key, values in report['groups'].items():
        writer.writerow((f'category={ascii(key)}', *values))
    return 'unit: toman\n' + buffer.getvalue().rstrip('\n')
