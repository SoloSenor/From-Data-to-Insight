from pipeline_lab.core import make_model
p = make_model()
print(list(p.named_steps))
print([s[0] for s in p.named_steps['pre'].transformers])
