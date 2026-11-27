from pathlib import Path
from tempfile import TemporaryDirectory
from eda_report.core import build
with TemporaryDirectory() as d:
    print(build('data', d)['h1_status'])
    print(', '.join(sorted(p.name for p in Path(d).iterdir())))
