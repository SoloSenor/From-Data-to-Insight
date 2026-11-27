import pandas as pd
s = '02/03/2025'
for fmt in ['%d/%m/%Y', '%m/%d/%Y']:
    print(pd.to_datetime(s, format=fmt).date())
