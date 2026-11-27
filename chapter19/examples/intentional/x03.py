from repeat_qc.core import HEADER, parse
bad = ','.join(HEADER) + '\nR1,S1,M,1,A\n'
parse(bad.encode('ascii'))
