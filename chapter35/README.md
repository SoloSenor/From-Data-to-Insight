# فصل ۳۵: انتخاب و اجرای روش‌های مقایسه

بسته شامل Word، PDF، Markdown، متن ساده، نوت‌بوک، تمرین و پروژه است. از ریشهٔ بسته با Python 3.11 اجرا کنید:

```bash
python -m pip install -r requirements.txt
python -m compare_lab data/scenarios.json --out-dir report-run
python -m pip install -r requirements-qa.txt
python -m unittest discover -s tests
python -O -m unittest discover -s tests
python tests/check_notebook_kernel.py
```

برای کنترل دفترچه، کرنل ثبت‌شدهٔ `python3` لازم است. فایل‌های `examples/intentional` عمداً خطادارند. داده‌ها و نتیجه‌ها برای تصمیم صنعتی، ادعای علّی یا ترخیص محصول معتبر نیستند.
