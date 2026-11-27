from mix_audit.core import read_data, summarize, weighted_mean
x = read_data('data/pellets.csv').query("period != 'current' or shift != 'day'")
s = summarize(x, ['period', 'shift'])
w = {'day': 0, 'night': 1}
print(*(weighted_mean(s, p, w) for p in ['baseline', 'current']))
