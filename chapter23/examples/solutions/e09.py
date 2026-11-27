from pathlib import Path
from tempfile import TemporaryDirectory
import pandas as pd
from source_audit.core import build
with TemporaryDirectory() as d:
    out = Path(d) / 'out'
    build('data', out)
    x = pd.read_csv(out / 'analysis.csv', dtype={'batch_id': 'string'})
    print(x.set_index('batch_id').loc[['003', '004'],
                                     'result_state'].tolist())
