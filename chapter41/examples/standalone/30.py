from tempfile import TemporaryDirectory
from feature_lab.core import run
with TemporaryDirectory() as d:
    r = run('data/batches.csv',d)
    print(r['synthetic'],r['winner'])
