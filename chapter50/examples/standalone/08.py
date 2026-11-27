from release_lab.core import verify, verify_outputs
print(f'inventory_ok: {not verify(".")}')
print(f'outputs_ok: {not verify_outputs(".", "outputs")}')
