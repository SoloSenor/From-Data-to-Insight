from sklearn.preprocessing import OneHotEncoder
m = OneHotEncoder().fit([['A'],['B']])
m.transform([['C']])
