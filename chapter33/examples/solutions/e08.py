pre, post = {'A': 3,'C': 9}, {'C': 7,'A': 5}
print([post[k]-pre[k] for k in sorted(pre)])
