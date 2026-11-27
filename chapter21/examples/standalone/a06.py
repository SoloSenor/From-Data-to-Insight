import pandas as pd
x = pd.to_datetime(1000, unit='ms', origin='unix', utc=True)
print(x.isoformat())
