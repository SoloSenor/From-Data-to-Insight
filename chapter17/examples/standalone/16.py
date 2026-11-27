from quality_audit.rules import count_value

for a, b in [('90', '95'), ('90', '90'), ('90', '')]:
    x, y = count_value(a), count_value(b)
    result = 'NOT_EVALUATED' if x is None or y is None else str(y <= x)
    print(a, repr(b), result)
