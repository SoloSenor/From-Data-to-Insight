import math
errors = [0, 0, 6]
print(f'{math.sqrt(sum(e*e for e in errors)/3):.3f}')
