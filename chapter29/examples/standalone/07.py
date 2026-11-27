prior, sensitivity, fpr = 0.02, 0.9, 0.1
p_alert = prior*sensitivity + (1-prior)*fpr
print(f'{p_alert:.3f}')
