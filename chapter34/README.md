# فصل ۳۴: اندازهٔ اثر، آزمون فرض و اهمیت عملی

درس‌نامه در قالب Word، PDF، Markdown و متن ساده، همراه با خلاصه، نوت‌بوک، کارگاه، داده و پروژه در بسته قرار دارد. از ریشهٔ پوشه با Python 3.11 اجرا کنید:

```bash
python -m pip install -r requirements.txt
python -m effect_lab data/paired-scenarios.csv --out-dir report-run
python -m pip install -r requirements-qa.txt
python -m unittest discover -s tests
python -O -m unittest discover -s tests
python tests/check_notebook_kernel.py
```

برای کنترل دفترچه، کرنل ثبت‌شدهٔ `python3` لازم است. مثال‌های `examples/intentional` عمداً ناسالم‌اند. اجرای `data/make_fixtures.py` ورودی مرجع مصنوعی را بازنویسی می‌کند. داده و آستانه‌های آموزشی برای تصمیم صنعتی، استنباط علّی یا ترخیص محصول معتبر نیستند.
