from mix_audit.core import read_data, summarize, measured_weights
s = summarize(read_data('data/pellets.csv'), ['period', 'shift'])
for p in ['baseline', 'current']:
    print(p, f"{measured_weights(s, p)['day']:.2%}")
