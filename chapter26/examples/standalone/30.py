from pathlib import Path
from tempfile import TemporaryDirectory
from time_audit.core import build
with TemporaryDirectory() as folder:
    status = build('data', folder)
    print(status['h1_direction_status'])
    print(', '.join(sorted(p.name for p in Path(folder).iterdir())))
