from source_audit.core import get_page
from source_audit.demo import demo_api
with demo_api('data/api-pages.json') as base:
    print(len(get_page(base, 1)['items']))
