import pandas as pd
with pd.ExcelFile('data/metadata.xlsx', engine='openpyxl') as f:
    print(f.sheet_names)
