# فصل ۳۶: آزمایش A/B و تصمیم‌گیری

بسته شامل Word، PDF، متن، نوت‌بوک، تمرین‌ها و پروژهٔ ساختگی است. دستورات را از ریشهٔ بسته با Python 3.11 اجرا کنید:

```bash
python -m pip install -r requirements.txt
python -m ab_lab data/outcomes.csv data/plan.json --out-dir report-run
python -m pip install -r requirements-qa.txt
python -m unittest discover -s tests
python -O -m unittest discover -s tests
python tests/check_notebook_kernel.py
```

برای اجرای نوت‌بوک از خط فرمان، کرنل ثبت‌شدهٔ `python3` لازم است. پوشهٔ `examples/intentional` عمداً خطادار است. داده‌ها برای تصمیم صنعتی، استنباط علّی واقعی یا ترخیص محصول معتبر نیستند.
