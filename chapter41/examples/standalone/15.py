import numpy as np
a = np.array([-1,-1,1,1])
b = np.array([-1,1,-1,1])
y = a*b
print(np.corrcoef([a,b,y])[:2,2].tolist())
