from tempfile import TemporaryDirectory
from compare_lab.core import run
with TemporaryDirectory() as out:
    r = run('data/scenarios.json', out)
    print(r['synthetic'], len(r['scenarios']))
