from source_audit.core import collect
pages = {1: {'items': [], 'next_page': 2},
         2: {'items': [], 'next_page': None}}
x, visited = collect(pages.__getitem__)
print(visited, len(x))
