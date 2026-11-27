from mix_audit.core import read_data, summarize, compare
s = summarize(read_data('data/pellets.csv'), ['period', 'shift'])
a = compare(s)[0][-1]
print(f"{a['baseline_n']:.2f} -> {a['current_n']:.2f} N")
