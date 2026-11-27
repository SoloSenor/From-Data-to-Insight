from io import BytesIO
import pandas as pd
f = pd.DataFrame({'id': ['007'], 'n': [12]})
b = BytesIO(f.to_parquet(index=False, engine='pyarrow'))
print(pd.read_parquet(b, columns=['id']).at[0, 'id'])
