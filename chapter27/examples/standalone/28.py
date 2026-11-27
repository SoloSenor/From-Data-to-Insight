from eda_report.analysis import read_monthly
from eda_report.core import scenario_rows, table_html
s = table_html(scenario_rows(read_monthly('data/monthly.csv')))
print('<caption>' in s, s.count('<tr>') - 1)
