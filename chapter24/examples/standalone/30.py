from pathlib import Path
from tempfile import TemporaryDirectory
from eda_audit.core import build
with TemporaryDirectory() as folder:
    q = build('data', Path(folder) / 'eda-run')['questions'][-1]
    print(q['id'], q['status'])
    print(q['limit'])
