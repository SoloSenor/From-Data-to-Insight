from pathlib import Path
from tempfile import TemporaryDirectory
import pandas as pd
from format_audit.core import build
with TemporaryDirectory() as d:
    out = Path(d) / 'out'
    build('data', out)
    x = pd.read_parquet(out / 'batches.parquet').set_index('batch_id')
    print(x.loc['002', 'mass_10g'], x.loc['003', 'mass_10g'])
    print(x.loc['003', 'sample_rows'], x.loc['004', 'sample_rows'])
