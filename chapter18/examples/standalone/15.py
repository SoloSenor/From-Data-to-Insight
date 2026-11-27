from decimal import Decimal
import re
for token in ['1,015', '1.015', '1,2,3']:
    valid = re.fullmatch(r'[0-9]+,[0-9]+', token)
    print(token, Decimal(token.replace(',', '.')) if valid else 'review')
