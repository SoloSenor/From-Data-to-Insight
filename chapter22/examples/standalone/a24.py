from io import BytesIO
import pandas as pd
import pyarrow.parquet as pq
f = pd.DataFrame({'n': pd.array([0, None], dtype='Int64')})
buf = BytesIO(f.to_parquet(engine='pyarrow', index=False))
schema = pq.read_schema(buf)
print(schema.field('n').type, schema.field('n').nullable)
