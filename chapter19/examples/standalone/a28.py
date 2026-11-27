from repeat_qc.core import fences, outside
_, limits = fences([7, 8, 9, 10, 11])
print([outside(v, limits) for v in [10, 18]])
