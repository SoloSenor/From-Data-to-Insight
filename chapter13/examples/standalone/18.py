import numpy as np

corrected = np.array([[100, 102, 99], [107, 111, 111]])
target = np.array([100, 110])
print(target[:, None].shape)
print((corrected - target[:, None]).tolist())
