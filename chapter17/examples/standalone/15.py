from quality_audit.rules import count_value

for text in ('0', '1000000', '1000001', '', ' '):
    print(repr(text), count_value(text))
