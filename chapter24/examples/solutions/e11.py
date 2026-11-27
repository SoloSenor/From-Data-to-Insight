from eda_audit.core import claim_log, read_data, summarize
x = read_data('data/pellets.csv')
log = claim_log(summarize(x, ['period']), summarize(x, ['period', 'shift']))
for item in log:
    if item['status'] == 'unresolved':
        print(item['id'], item['limit'])
