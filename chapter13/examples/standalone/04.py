import numpy as np

values = [97, 99, 100, 103]
loop = [abs(value - 100) <= 2 for value in values]
array = np.abs(np.array(values) - 100) <= 2
print(loop)
print(array.tolist() == loop)
