from sklearn.impute import SimpleImputer
m = SimpleImputer(strategy='median').fit([[2],[6]])
print(m.transform([[float('nan')]])[0,0])
