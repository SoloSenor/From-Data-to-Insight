from decimal import Decimal
from clean_qc.core import MOISTURE_FACTORS, measurement
for token in ['-0.01', '0', '1', '1.001']:
    out = measurement(token, 'fraction', MOISTURE_FACTORS, 'pct', Decimal('100'))
    print(token, out.state, out.reason)
