import pandas as pd
f = pd.DataFrame({'id': ['001']})
print(f.to_csv().splitlines()[0])
