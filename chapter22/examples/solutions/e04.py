import pandas as pd
with pd.ExcelFile('data/metadata.xlsx') as w:
    print(set(w.sheet_names) == {'batches', 'schema'})
