# فصل ۳۱: توزیع نمونه‌گیری و برآورد

درس‌نامه در `chapter-31-fa.docx`، `chapter-31-fa.pdf` و `chapter-31-full-fa.md` است. نوت‌بوک `notebooks/31-sampling-distribution-estimation.ipynb` از ریشهٔ بسته یا از پوشهٔ نوت‌بوک اجرا می‌شود. در `examples/`، مثال‌های مستقل، پاسخ‌ها و خطاهای عمدی در پوشه‌های جدا آمده‌اند.

از ریشهٔ بستهٔ استخراج‌شده و در محیط مجازی Python 3.11 اجرا کنید:

```bash
python -m pip install -r requirements.txt
python -m estimation_lab data/scenarios.csv --out-dir report-run
python -m examples.standalone.22
```

برای آزمایش نوسان مونت‌کارلو `--seed 42` را اضافه کنید. هر سطر از `data/scenarios.csv` یک پیکربندی است، نه یک واحد مشاهده‌شده. خروجی‌های مرجع در `outputs/` هستند. تطابق بایت‌به‌بایت در محیط آزمون بررسی شده و در سیستم دیگر، به‌ویژه برای نمودار، تضمین نمی‌شود.

کنترل کیفیت:

```bash
python -m pip install -r requirements-qa.txt
python -m unittest discover -s tests
python -O -m unittest discover -s tests
python tests/check_notebook_kernel.py
```

داده‌ها و مدل‌ها ساختگی‌اند؛ برای استنباط علّی، تصمیم صنعتی یا ترخیص محصول طراحی نشده‌اند.
