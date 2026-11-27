# فصل ۳۹: تفکیک داده و ارزیابی اولیه

از ریشهٔ بسته با Python 3.11:

```bash
python -m pip install -r requirements.txt
python -m split_lab data/batches.csv --out-dir report-run
python -m pip install -r requirements-qa.txt
python -m unittest discover -s tests
python -O -m unittest discover -s tests
python tests/check_notebook_kernel.py
```

داده ساختگی است. نوت‌بوک به کرنل python3 نیاز دارد. مثال‌های مسیر `examples/intentional` عمداً خطادارند.
