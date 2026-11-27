from mix_audit.core import read_data, summarize, compare
x = read_data('data/pellets.csv').query("batch_id != '010'")
s = summarize(x, ['period', 'shift'])
print(f"{compare(s)[0][0]['change_n']:+.2f} N")
