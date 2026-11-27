from statistics import pstdev
from bootstrap_lab.core import resample
x = resample([2, 6], reps=10000)
print(f'{pstdev([2,4,4,6]):.3f}', f'{x.std(ddof=1):.3f}')
