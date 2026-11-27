from io import BytesIO
import pandas as pd
raw = b'\xef\xbb\xbfid;mass\n001;2\n'
x = pd.read_csv(BytesIO(raw), sep=';', encoding='utf-8-sig')
print(x.columns.tolist())
