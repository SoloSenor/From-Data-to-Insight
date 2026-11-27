from source_audit.core import SourceError, get_page
from source_audit.demo import demo_api
with demo_api('data/api-pages.json') as base:
    try:
        get_page(base, 99)
    except SourceError as e:
        print(str(e))
