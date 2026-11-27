from repeat_qc.core import HEADER, parse
line = 'R1,S1,M,1,A,7.0\n'
raw = (','.join(HEADER) + '\n' + line * 2).encode('ascii')
try:
    parse(raw)
except ValueError as exc:
    print(exc)
