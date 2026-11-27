from mix_audit.core import read_data, summarize, compare
s = summarize(read_data('data/pellets.csv'), ['period', 'shift'])
a, b = compare(s)[0][:2]
print(f"Observed: {a['change_n']:+.2f} N")
print(f"Fixed baseline mix: {b['change_n']:+.2f} N")
