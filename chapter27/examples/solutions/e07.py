from eda_report.analysis import read_monthly
from eda_report.core import scenario_rows
r = scenario_rows(read_monthly('data/monthly.csv'))[-1]
print(r['used_2023'], r['used_2024'], f"{r['delta_n']:+.1f} N")
