from clean_qc.core import profile
rows = [{'shift': 'A', 'moisture_state': 'not_applicable', 'moisture_pct': ''}] * 2
all_rows = profile(rows)[0]
print('applicable:', all_rows[2], 'coverage:', all_rows[8] or 'NA')
