from io import BytesIO
import pandas as pd
buf = BytesIO()
with pd.ExcelWriter(buf, engine='openpyxl') as w:
    pd.DataFrame({'id': ['001']}).to_excel(
        w, sheet_name='batches', index=False)
    pd.DataFrame({'unit': ['kg']}).to_excel(
        w, sheet_name='notes', index=False)
buf.seek(0)
with pd.ExcelFile(buf) as f:
    print(f.sheet_names)
