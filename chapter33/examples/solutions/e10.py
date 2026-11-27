from design_lab.core import audit
u = {'a': ('H','treated',{'1': 30}), 'b': ('L','control',{'2': 8}),
     'c': ('L','treated',{'3': 10})}
print(audit(u)['equal_block_difference'])
