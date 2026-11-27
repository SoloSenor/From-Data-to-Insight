from io import StringIO
import pandas as pd
raw = StringIO('{"n":1}\n{"n":2}\n{"n":3}\n')
with pd.read_json(raw, lines=True, chunksize=2) as reader:
    print([int(chunk['n'].sum()) for chunk in reader])
