# فصل ۳۰: جامعه، نمونه و سوگیری

درس‌نامه در `chapter-30-fa.docx`، `chapter-30-fa.pdf` و `chapter-30-full-fa.md` است. نوت‌بوک، مثال‌های مستقل، پاسخ‌ها و خطاهای عمدی آموزشی در پوشه‌های `notebooks/` و `examples/` آمده‌اند.

از ریشهٔ بستهٔ استخراج‌شده در محیط مجازی Python 3.11 اجرا کنید:

```bash
python -m pip install -r requirements.txt
python -m sampling_audit data/population.csv --out-dir report-run
python -m examples.standalone.06
```

برای تغییر قرعه‌ها `--seed 42` را اضافه کنید؛ نرخ‌های جامعه، چارچوب و پاسخ‌دهندگان نباید تغییر کنند. داده‌ها ساختگی‌اند و نتیجه برای تصمیم صنعتی، استنباط علّی یا ترخیص محصول معتبر نیست. بازتولید دقیق نمودار در محیط دیگر تضمین نمی‌شود.

نوت‌بوک `notebooks/30-population-sampling-bias.ipynb` از ریشه یا پوشهٔ نوت‌بوک اجرا می‌شود. کنترل کیفیت:

```bash
python -m pip install -r requirements-qa.txt
python -m unittest discover -s tests
python -O -m unittest discover -s tests
python tests/check_notebook_kernel.py
```
