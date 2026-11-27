from mix_audit.core import read_data, summarize, reversal
s = summarize(read_data('data/pellets.csv'), ['period', 'shift'])
print(reversal(s))
