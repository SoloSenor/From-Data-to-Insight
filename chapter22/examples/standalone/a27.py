import pandas as pd
f = pd.DataFrame({'id': ['001', '002'], 'mass': [1.5, None]})
print(f.to_csv(index=False, sep=';', decimal=',',
               na_rep='', lineterminator='\n'), end='')
