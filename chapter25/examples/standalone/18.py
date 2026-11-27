for w_day in [.25, .5, .75]:
    print(f'{w_day:.2f}', w_day * 20 + (1 - w_day) * -20)
