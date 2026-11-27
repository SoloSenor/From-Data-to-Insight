from tempfile import TemporaryDirectory
from split_lab.core import run
with TemporaryDirectory() as d:
    r = run('data/batches.csv',d)
    print(r['synthetic'],r['forward']['locked_model'])
