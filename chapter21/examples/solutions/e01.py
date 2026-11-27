import pandas as pd
x = pd.to_datetime(['2020-02-29', '2021-02-29'], errors='coerce')
print(x.notna().tolist())
