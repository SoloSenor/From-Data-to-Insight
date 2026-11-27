from mix_audit.core import read_data, summarize, measured_weights
s = summarize(read_data('data/pellets.csv'), ['period', 'shift'])
for p in ['baseline', 'current']:
    print(p, *(f'{k}={v:.2%}' for k, v in measured_weights(s, p).items()))
