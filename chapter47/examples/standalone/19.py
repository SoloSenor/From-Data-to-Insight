import numpy as np
from sklearn.cluster import AgglomerativeClustering, DBSCAN
from sklearn.decomposition import PCA
from sklearn.metrics import adjusted_rand_score
from sklearn.preprocessing import StandardScaler
from cluster_lab.core import (FEATURES, REF, FORWARD, choose, kmeans,
                              load, safe_silhouette, study)
x = load('data/batches.csv')
sc = StandardScaler().fit(x[REF])
z = sc.transform(x)
r, f = z[REF], z[FORWARD]
km = kmeans(3).fit(r)
pca = PCA(n_components=2, svd_solver='full').fit(r)

d = DBSCAN(eps=.55, min_samples=8).fit_predict(r)
m = d != -1
print(int(m.sum()), round(safe_silhouette(r[m], d[m]), 3))
