from io import BytesIO
import pandas as pd
f = pd.DataFrame({'n': [1, 2, 3]})
buf = BytesIO(f.to_parquet(engine='pyarrow', index=False))
x = pd.read_parquet(buf, engine='pyarrow', filters=[('n', '>=', 2)])
print(x['n'].tolist())
