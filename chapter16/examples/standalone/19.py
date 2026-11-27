from math import sqrt

units = [2, 4]
area = [12 * n for n in units]
ratio = area[1] / area[0]
print('areas:', area)
print(f'area ratio: {ratio:.2f}, scale ratio: {sqrt(ratio):.2f}')
