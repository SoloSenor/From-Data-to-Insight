from sklearn.preprocessing import StandardScaler
s = StandardScaler().fit([[2],[2]])
print(s.scale_[0],s.transform([[2]])[0,0])
