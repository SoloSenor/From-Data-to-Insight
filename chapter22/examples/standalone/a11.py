import pandas as pd
x = pd.read_excel('data/metadata.xlsx', sheet_name='batches',
                  dtype={'batch_id': 'string'}, engine='openpyxl')
print(x.at[0, 'batch_id'], x.at[0, 'line'])
