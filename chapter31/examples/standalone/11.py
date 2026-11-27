from statistics import pstdev
from estimation_lab.core import exact_toy
print(f'{pstdev([2,4,6]):.3f}', f'{pstdev(exact_toy()):.3f}')
