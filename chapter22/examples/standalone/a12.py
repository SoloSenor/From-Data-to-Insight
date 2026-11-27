import pandas as pd
x = pd.read_excel('data/metadata.xlsx', engine='openpyxl',
                  sheet_name=['batches', 'schema'])
print([(k, len(v)) for k, v in x.items()])
