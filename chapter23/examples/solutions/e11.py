from pathlib import Path
from tempfile import TemporaryDirectory
from source_audit.core import build
with TemporaryDirectory() as d:
    out = Path(d) / 'out'
    build('data', out)
    print(sorted(p.name for p in out.iterdir()))
