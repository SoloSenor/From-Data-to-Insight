import numpy as np

value = 0.3 - 0.2
print(value == 0.1)
print(bool(np.isclose(value, 0.1, rtol=0, atol=1e-12)))
