import pandas as pd

df = pd.DataFrame({'shift': ['A', 'A'], 'checked': [10, 90],
                   'passed': [10, 72]})
for label, data in [('all', df), ('large-only', df[df['checked'] >= 50])]:
    rate = data['passed'].sum() / data['checked'].sum()
    print(f'{label}: {rate:.0%}')
