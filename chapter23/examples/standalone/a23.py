from source_audit.core import SourceError, collect
try:
    collect(lambda p: {'items': [], 'next_page': p + 1}, max_pages=1)
except SourceError as e:
    print(str(e))
