p = {5:.03, 10:.07, 21:.09}
print(any(x < .05 for x in p.values()), p[21] < .05)
