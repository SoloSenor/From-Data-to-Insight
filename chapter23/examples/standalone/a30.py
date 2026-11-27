from pathlib import Path
from tempfile import TemporaryDirectory
import pandas as pd
from source_audit.core import build
with TemporaryDirectory() as d:
    out = Path(d) / 'out'
    build('data', out)
    x = pd.read_csv(out / 'analysis.csv', dtype={'batch_id': 'string'})
    print(x.at[0, 'batch_id'], x.at[1, 'iron_pct'])
