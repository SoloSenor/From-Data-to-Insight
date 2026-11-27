from mix_audit.core import read_data, summarize, compare
x = read_data('data/pellets.csv')
a = compare(summarize(x, ['period', 'shift']))
b = compare(summarize(x.iloc[::-1], ['period', 'shift']))
print(a == b)
