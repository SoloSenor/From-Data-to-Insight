from mix_audit.core import read_data, summarize, compare
s = summarize(read_data('data/pellets.csv'), ['period', 'shift'])
for r in compare(s)[0]:
    print(r['method'], f"{r['change_n']:+.2f} N")
