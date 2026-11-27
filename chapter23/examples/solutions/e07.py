from source_audit.core import collect
x, visited = collect(lambda _: {'items': [], 'next_page': None})
print(x.empty, visited)
