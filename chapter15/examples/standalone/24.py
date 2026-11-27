import pandas as pd

rates = pd.DataFrame({'easy': [0.9, 0.8], 'hard': [0.2, 0.1]},
                     index=['A', 'B'])
weights = pd.Series({'easy': 0.5, 'hard': 0.5})
out = rates.mul(weights, axis='columns').sum(axis=1, min_count=2)
print({key: f'{val:.1%}' for key, val in out.items()})
