from mix_audit.core import read_data, summarize, weighted_mean
s = summarize(read_data('data/pellets.csv'), ['period', 'shift'])
w = {'day': .6, 'night': .4}
a = weighted_mean(s, 'baseline', w)
b = weighted_mean(s, 'current', w)
print(f'{b:.2f} N; change {b - a:+.2f} N')
