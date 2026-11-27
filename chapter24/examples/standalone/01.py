plan = {'unit': 'batch', 'metric': 'mean measured strength',
        'compare': ('baseline', 'current')}
print(plan['unit'], plan['metric'], *plan['compare'], sep=' | ')
