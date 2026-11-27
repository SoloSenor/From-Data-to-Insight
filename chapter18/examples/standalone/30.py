from pathlib import Path
from tempfile import TemporaryDirectory
from clean_qc import publish
with TemporaryDirectory() as temp:
    report = publish('data/lab_batches.csv', Path(temp) / 'out')
    print(report)
