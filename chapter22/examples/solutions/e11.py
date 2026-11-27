from pathlib import Path
from tempfile import TemporaryDirectory
import pandas as pd
from format_audit.core import build
with TemporaryDirectory() as d:
    out = Path(d) / 'out'
    build('data', out)
    x = pd.read_parquet(out / 'batches.parquet').set_index('batch_id')
    print(f"{x.loc['001', 'mean_iron_pct']:.1f}")
