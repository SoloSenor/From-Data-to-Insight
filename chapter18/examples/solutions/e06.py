from clean_qc.core import MASS_FACTORS, measurement
value = measurement('875000', 'mg', MASS_FACTORS, 'g')
print(value.text, 'g', value.reason)
