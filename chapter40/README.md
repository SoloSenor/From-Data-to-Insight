# فصل ۴۰ — پیش‌پردازش با Pipeline

جلد دوم، بخش «طراحی فرایند پیش‌بینی معتبر». فایل‌های Word، PDF و Markdown فصل در ریشهٔ بسته‌اند. پروژه از یک مجموعهٔ کاملاً ساختگی استفاده می‌کند؛ خروجی نه شاهد رابطهٔ علّی است و نه برای تصمیم صنعتی یا ترخیص محصول معتبر است.

از ریشهٔ بسته اجرا کنید. محیط آزموده‌شده Python 3.11 است؛ نسخهٔ کتابخانه‌ها در فایل‌های نیازمندی آمده است.

```bash
python -m pip install -r requirements.txt
python -m pipeline_lab data/batches.csv --out-dir report-run
python -m unittest discover -s tests -p 'test_*.py'
python -O -m unittest discover -s tests -p 'test_*.py'
```

برای بازسازی دادهٔ نمونه، `python data/make_fixture.py` را اجرا کنید. این کار فایل `data/batches.csv` را بازنویسی می‌کند. اجرای پروژه سه خروجی در پوشهٔ مقصد می‌سازد: گزارش JSON، پیش‌بینی‌های CSV و نمودار PNG. نمونهٔ مرجع آن‌ها در `outputs/` است.

نوت‌بوک: `notebooks/40-pipeline.ipynb`. برای بررسی با کرنل:

```bash
python -m pip install -r requirements-qa.txt
python -m ipykernel install --user --name python3
python tests/check_notebook_kernel.py
```

اگر از قبل کرنل `python3` به همین محیط اشاره می‌کند، نصب دوبارهٔ کرنل لازم نیست. مثال‌های مستقل در `examples/standalone` و پاسخ تمرین‌ها در `examples/solutions` هستند. فایل‌های `examples/intentional` برای آموزش استثناها و نتیجه‌های منطقی غلط‌اند و نباید به‌عنوان نمونهٔ صحیح اجرا شوند.
