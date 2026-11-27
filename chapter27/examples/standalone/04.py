from eda_report.analysis import read_monthly
from eda_report.core import scenario_rows
rows = scenario_rows(read_monthly('data/monthly.csv'))
for r in rows[:2]:
    print(r['scenario'], f"{r['delta_n']:+.1f} N")
