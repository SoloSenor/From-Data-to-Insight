from source_audit.core import collect, get_page, read_sql, reconcile
from source_audit.demo import demo_api
b = read_sql('data/batches.sql')
with demo_api('data/api-pages.json') as base:
    x, _ = collect(lambda p: get_page(base, p))
table, unmatched = reconcile(b, x)
print(table['result_state'].tolist())
