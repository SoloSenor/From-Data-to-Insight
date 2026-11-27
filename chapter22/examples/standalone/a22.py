from io import BytesIO
import pandas as pd
f = pd.DataFrame({'n': pd.array([0, None], dtype='Int64')})
buf = BytesIO()
f.to_parquet(buf, engine='pyarrow', index=False)
buf.seek(0)
x = pd.read_parquet(buf, engine='pyarrow')
print(x['n'].tolist(), str(x['n'].dtype))
