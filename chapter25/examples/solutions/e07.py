day, night = 18, -6
w = -night / (day - night)
print(f'day={w:.2f}; change={w * day + (1 - w) * night:.2f}')
