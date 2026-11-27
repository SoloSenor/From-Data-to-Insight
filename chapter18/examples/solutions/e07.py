from decimal import Decimal
from clean_qc.core import MOISTURE_FACTORS, measurement
for raw in ['0.1', '1.1']:
    value = measurement(raw, 'fraction', MOISTURE_FACTORS, 'pct', Decimal('100'))
    print(value.text or 'NA', value.state)
