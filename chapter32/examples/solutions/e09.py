from tempfile import TemporaryDirectory
from bootstrap_lab.core import run
with TemporaryDirectory() as out:
    report = run('data/readings.csv', out, reps=500)
print(report['reps'], report['batches'])
