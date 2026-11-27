from eda_audit.core import read_data, summarize
x = read_data('data/pellets.csv')
a = summarize(x, ['period', 'shift'])
b = summarize(x.iloc[::-1], ['period', 'shift'])
print(a.equals(b))
