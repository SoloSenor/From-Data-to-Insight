from mix_audit.core import read_data, summarize, measured_weights, weighted_mean
s = summarize(read_data('data/pellets.csv'), ['period', 'shift'])
for p in ['baseline', 'current']:
    print(p, f'{weighted_mean(s, p, measured_weights(s, p)):.2f} N')
