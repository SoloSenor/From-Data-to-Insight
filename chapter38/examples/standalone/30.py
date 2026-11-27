from tempfile import TemporaryDirectory
from predict_lab.core import run
with TemporaryDirectory() as d:
    r = run('data/batches.csv', d)
    print(r['synthetic'], r['training_rows'], r['evaluation_rows'])
