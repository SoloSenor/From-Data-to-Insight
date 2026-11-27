from format_audit.core import read_batches
n = read_batches('data/batches.csv')['mass_10g']
print(n.sum(min_count=1), n.count())
