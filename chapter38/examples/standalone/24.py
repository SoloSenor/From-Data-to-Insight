from predict_lab.core import load, split, line
train, _ = split(load('data/batches.csv'), 26)
a, b = line([r[2] for r in train], [r[3] for r in train])
print(f'{a:.3f} {b:.3f}')
