from mix_audit.core import read_data, summarize, decompose
s = summarize(read_data('data/pellets.csv'), ['period', 'shift'])
r = decompose(s)
for k, v in r.items():
    print(k, f'{v:+.2f}' if isinstance(v, float) else v)
