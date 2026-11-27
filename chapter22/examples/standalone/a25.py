from io import BytesIO
import pandas as pd
f = pd.DataFrame({'id': pd.array(['001', None], dtype='string')})
buf = BytesIO(f.to_parquet(engine='pyarrow', index=False))
x = pd.read_parquet(buf, engine='pyarrow')
pd.testing.assert_frame_equal(x, f, check_exact=True)
print('round trip ok')
