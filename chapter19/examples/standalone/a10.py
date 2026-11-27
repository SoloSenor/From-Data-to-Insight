from repeat_qc.core import measurement
for token in ['-0.1', '0', '100', '100.1']:
    print(token, measurement(token)[0])
