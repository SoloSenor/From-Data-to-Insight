from pathlib import Path
from tempfile import TemporaryDirectory
from mix_audit.core import build
with TemporaryDirectory() as folder:
    out = Path(folder) / 'report'
    build('data', out)
    print(', '.join(sorted(p.name for p in out.iterdir())))
