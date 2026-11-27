from quality_audit.rules import count_value

for value in ('8', '8.0', '0', '-3'):
    print(repr(value), count_value(value))
