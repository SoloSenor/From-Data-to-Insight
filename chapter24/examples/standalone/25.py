from eda_audit.core import claim_log, read_data, summarize
x = read_data('data/pellets.csv')
log = claim_log(summarize(x, ['period']), summarize(x, ['period', 'shift']))
print([(r['id'], r['status']) for r in log])
