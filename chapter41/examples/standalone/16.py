from sklearn.feature_selection import f_regression
import numpy as np
x = np.array([[-2,2],[-1,1],[0,0],[1,-1],[2,-2]])
s,_ = f_regression(x,np.array([1,1,2,2,4]))
print(round(s[0],4)==round(s[1],4))
