from eda_audit.core import read_data
s = read_data('data/pellets.csv')['strength_n']
q1, q3 = s.quantile([0.25, 0.75], interpolation='linear')
print(f'Q1={q1:.1f}; Q3={q3:.1f}; IQR={q3 - q1:.1f}')
