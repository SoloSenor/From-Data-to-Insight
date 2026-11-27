from by_shift.metrics import make_report, render_report
from by_shift.source import read_batches

print(render_report(make_report(read_batches('data/batches.csv'))))
