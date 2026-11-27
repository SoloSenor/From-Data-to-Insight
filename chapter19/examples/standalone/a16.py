from repeat_qc.core import fences
status, bounds = fences([7, 7.1, 7.2, 7.4, 12])
print(status)
print(' '.join(f'{v:.2f}' for v in bounds))
