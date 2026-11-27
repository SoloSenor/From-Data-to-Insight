from io import BytesIO
import pandas as pd
f = pd.DataFrame({'id': ['001'], 'line': ['L1']})
buf = BytesIO(f.to_parquet(engine='pyarrow', index=False))
print(pd.read_parquet(buf, columns=['id']).columns.tolist())
