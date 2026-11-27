from sklearn.preprocessing import StandardScaler
m = StandardScaler().fit([[2],[6]])
print(m.transform([[10]])[0,0])
