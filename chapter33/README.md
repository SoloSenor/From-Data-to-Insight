# فصل ۳۳: طراحی مطالعه و مقایسهٔ معتبر

بسته شامل درس‌نامهٔ Word، PDF، Markdown و TXT، خلاصه، نوت‌بوک، کارگاه و پروژهٔ مصنوعی است. از ریشهٔ پوشه با Python 3.11 اجرا کنید:

```bash
python -m pip install -r requirements.txt
python -m design_lab data/observational.csv data/trial.csv --out-dir report-run
python -m pip install -r requirements-qa.txt
python -m unittest discover -s tests
python -O -m unittest discover -s tests
python tests/check_notebook_kernel.py
```

برای اجرای نوت‌بوک به کرنل ثبت‌شدهٔ `python3` نیاز است. فایل‌های `examples/intentional` خطاهای آموزشی و عمدی‌اند. `data/make_fixtures.py` داده‌ها را در همان پوشه بازسازی می‌کند؛ این فرمان فایل‌های CSV موجود را بازنویسی می‌کند. خروجی پروژه برای تصمیم صنعتی، ادعای علّی واقعی یا ترخیص محصول نیست.
