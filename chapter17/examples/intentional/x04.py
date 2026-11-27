raw = ['', '0', '5']
print(sum(int(x or '0') == 0 for x in raw))
