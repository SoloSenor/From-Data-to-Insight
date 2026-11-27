from urllib.request import ProxyHandler, build_opener
from source_audit.demo import demo_api
with demo_api('data/api-pages.json') as base:
    client = build_opener(ProxyHandler({}))
    with client.open(base + '/results?page=1', timeout=2) as response:
        print(response.status, response.headers.get_content_type())
