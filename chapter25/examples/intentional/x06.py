from mix_audit.core import read_data, summarize, compare
s = summarize(read_data('data/pellets.csv'), ['period', 'shift'])
print(f"{compare(s)[0][0]['change_n']:.2f}")
