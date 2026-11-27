from io import BytesIO
import pandas as pd
pd.read_csv(BytesIO(b'name\ncaf\xc3\xa9\n'), encoding='ascii')
