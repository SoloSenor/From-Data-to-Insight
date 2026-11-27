import pandas as pd
status = pd.Series(['observed', 'missing', 'invalid', 'unknown', 'not_applicable'])
num = status.eq('observed').sum()
den = status.ne('not_applicable').sum()
print(f'coverage: {num}/{den} ({num / den:.0%})')
