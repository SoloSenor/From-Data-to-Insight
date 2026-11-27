from pathlib import Path
from array_report.reporting import format_report, run_report

report = run_report(Path('data/orders.csv'))
print(format_report(report))
