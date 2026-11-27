from design_lab.core import run
from tempfile import TemporaryDirectory
with TemporaryDirectory() as d:
    r = run('data/observational.csv', 'data/trial.csv', d)
    print(r['observational']['crude_unit_difference'])
