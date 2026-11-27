bounds = [(8,10),(11,13),(9,12)]
print(sum(lo <= 10 <= hi for lo, hi in bounds), len(bounds))
