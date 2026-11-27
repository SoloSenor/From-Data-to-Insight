import pandas as pd
from eda_audit.core import paired_summary
x = pd.DataFrame({'shift': ['day'] * 3, 'moisture_pct': [8] * 3,
                  'strength_n': [300, 310, 320]})
p = paired_summary(x).set_index('shift')
print(p.at['day', 'complete_pairs'], pd.isna(p.at['day', 'pearson_r']))
