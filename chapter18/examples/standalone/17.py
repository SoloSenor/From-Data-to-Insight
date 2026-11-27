from decimal import Decimal
from clean_qc.core import MOISTURE_FACTORS, measurement
for unit in ['fraction', 'pct', 'pp']:
    out = measurement('0.084', unit, MOISTURE_FACTORS, 'pct', Decimal('100'))
    print(unit, out.text or 'NA', out.state)
