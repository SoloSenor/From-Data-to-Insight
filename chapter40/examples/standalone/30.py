from tempfile import TemporaryDirectory
from pipeline_lab.core import run
with TemporaryDirectory() as d:
    r = run('data/batches.csv',d)
    print(r['synthetic'],r['test']['category_unseen'])
