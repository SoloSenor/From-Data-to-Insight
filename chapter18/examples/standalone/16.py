from decimal import Decimal
from clean_qc.core import MASS_FACTORS, measurement
for token, unit in [('1015000', 'mg'), ('1015', 'g'), ('1.015', 'kg')]:
    out = measurement(token, unit, MASS_FACTORS, 'g')
    print(f'{token} {unit} -> {out.text} g [{out.reason}]')
