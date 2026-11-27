from pipeline_lab.core import make_model
print(make_model(10).get_params()['reg__alpha'])
