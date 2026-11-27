def coverage(column):
    return sum(x != '' for x in column) / len(column) if column else None

print('empty:', coverage([]))
print(f"populated: {coverage(['0', '', '4', '5']):.0%}")
