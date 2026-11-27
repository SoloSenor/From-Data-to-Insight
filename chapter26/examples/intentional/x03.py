from time_audit.core import compare, read_monthly
print(compare(read_monthly('data/monthly.csv'), 'best_result'))
