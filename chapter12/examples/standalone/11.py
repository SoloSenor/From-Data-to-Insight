import numpy as np

ids = np.array(['O001', 'O002', 'O003'])
prices = np.array([120000, 800000, 30000])
mask = ids == 'O003'
print(prices[mask].tolist(), prices[::-1][mask].tolist())
print(prices[::-1][ids[::-1] == 'O003'].tolist())
