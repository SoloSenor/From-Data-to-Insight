import pandas as pd
x = pd.to_datetime(['2024-02-29', '2025-02-29'], errors='coerce')
print(x.notna().tolist())
