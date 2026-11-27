from source_audit.core import collect, get_page
from source_audit.demo import demo_api
with demo_api('data/api-pages.json') as base:
    x, visited = collect(lambda p: get_page(base, p))
print(visited, x['batch_id'].nunique())
