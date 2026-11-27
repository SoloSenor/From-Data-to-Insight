from io import BytesIO
from openpyxl import Workbook
import pandas as pd
w = Workbook()
w.active.append(['Monthly report'])
w.active.append(['batch_id', 'mass'])
w.active.append(['001', 10])
buf = BytesIO()
w.save(buf)
buf.seek(0)
x = pd.read_excel(buf, header=1, dtype={'batch_id': 'string'})
print(x.columns.tolist(), x.at[0, 'batch_id'])
