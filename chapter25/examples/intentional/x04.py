from mix_audit.core import read_data, summarize, measured_weights
s = summarize(read_data('data/pellets.csv'), ['period', 'shift'])
print(measured_weights(s, 'today'))
