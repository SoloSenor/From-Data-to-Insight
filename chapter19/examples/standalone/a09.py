from repeat_qc.core import measurement
for token in ['', '0', 'NaN']:
    print(repr(token), measurement(token))
