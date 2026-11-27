import json

case = {'record_no': 7, 'field': 'batch_id', 'status': 'open',
        'reason': 'Check retest or repeated export', 'approved_by': None}
print(json.dumps(case, sort_keys=True))
