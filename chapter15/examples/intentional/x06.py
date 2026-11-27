import pandas as pd

x = pd.DataFrame({'checked': [10, 90], 'passed': [10, 72]})
print(f"{x['passed'].div(x['checked']).mean():.0%}")
