import random
from sampling_audit.core import load, sample
frame = [r for r in load('data/population.csv') if r.covered]
print([r.unit_id for r in sample(frame, 5, random.Random(30))])
