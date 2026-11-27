from openpyxl import Workbook
cell = Workbook().active['A1']
cell.value = 1
cell.number_format = '000'
print(cell.value, cell.data_type, cell.number_format)
