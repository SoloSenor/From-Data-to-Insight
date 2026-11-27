# فصل ۳۸: صورت‌بندی مسئلهٔ پیش‌بینی

جلد دوم، بخش طراحی فرایند پیش‌بینی معتبر. از ریشهٔ بسته با Python 3.11 اجرا کنید:

```bash
python -m pip install -r requirements.txt
python -m predict_lab data/batches.csv --out-dir report-run
python -m pip install -r requirements-qa.txt
python -m unittest discover -s tests
python -O -m unittest discover -s tests
python tests/check_notebook_kernel.py
```

آزمایش نوت‌بوک به کرنل `python3` نیاز دارد. مثال‌های `examples/intentional` عمداً اشتباه‌اند. داده آموزشی است و نتیجه برای تصمیم صنعتی یا ترخیص معتبر نیست.
