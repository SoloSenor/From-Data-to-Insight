from repeat_qc.core import measurement
print([measurement(v)[0] for v in ('0', '', '???', '101')])
