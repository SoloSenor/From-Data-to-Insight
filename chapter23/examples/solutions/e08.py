from source_audit.core import collect
fetch = lambda p: {'items': [], 'next_page': 2 if p == 1 else None}
print(collect(fetch, max_pages=2)[1])
