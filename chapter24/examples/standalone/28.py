from pathlib import Path
from tempfile import TemporaryDirectory
from eda_audit.core import build
with TemporaryDirectory() as folder:
    out = Path(folder) / 'eda-run'
    result = build('data', out)
    print(sorted(p.name for p in out.iterdir()))
    print(result['rows'], result['measured_strength'])
