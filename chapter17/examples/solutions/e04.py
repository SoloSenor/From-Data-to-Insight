from collections import Counter
from quality_audit.rules import count_value

pairs = [('10', '8'), ('10', '11'), ('10', ''), ('0', '0'), ('-1', '0')]
result = Counter()
for raw_a, raw_b in pairs:
    a, b = count_value(raw_a), count_value(raw_b)
    if a is None or b is None:
        result['not_evaluated'] += 1
    else:
        result['pass' if b <= a else 'fail'] += 1
print(dict(sorted(result.items())))
