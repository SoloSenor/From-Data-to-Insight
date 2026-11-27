import pandas as pd

rates = pd.DataFrame({'easy': [0.9, 0.8], 'hard': [0.2, None]})
print(rates.mul(0.5).sum(axis=1, min_count=2).tolist())
