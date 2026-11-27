from source_audit.core import SourceError, collect
try:
    collect(lambda _: {'items': [], 'next_page': 1})
except SourceError as e:
    print(str(e))
