from tempfile import TemporaryDirectory
from effect_lab.core import run
with TemporaryDirectory() as out:
    r = run('data/paired-scenarios.csv', out)
    print(r['synthetic'], len(r['scenarios']))
