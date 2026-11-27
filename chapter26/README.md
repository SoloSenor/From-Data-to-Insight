# فصل ۲۶ — اکتشاف الگوهای زمانی و تحلیل حساسیت

درس‌نامهٔ اصلی: `chapter-26-full-fa.md` و نسخه‌های TXT، DOCX و PDF. کد و خروجی‌های آموزشی ASCII و چپ‌به‌راست‌اند. دفترچه در `notebooks/26-time-sensitivity.ipynb` است. نمونه‌ها، پاسخ تمرین‌ها و خطاهای عمدی در سه پوشهٔ جداگانهٔ `examples/` قرار دارند.

از ریشهٔ بسته با Python 3.11 و در محیط مجزا اجرا کنید:

```bash
python -m pip install -r requirements.txt
python -m time_audit data --out-dir audit-run
python examples/standalone/01.py
```

پروژه ۴ فایل می‌سازد: `monthly-grid.csv` برای تقویم، پوشش و پنجره‌های متحرک؛ `sensitivity.csv` برای سناریوها؛ `findings.json` برای خلاصهٔ توصیفی؛ و `timeline.png` برای خط زمانی. مراجع در `outputs/` هستند. بهتر است در پوشهٔ دیگری خروجی بگیرید تا مرجع بازنویسی نشود. مسیر جاری دفترچه باید ریشهٔ بسته یا پوشهٔ `notebooks/` باشد.

کنترل کیفیت از ریشهٔ بسته:

```bash
python -m pip install -r requirements-qa.txt
python -c "from matplotlib import font_manager"
python -m unittest discover -s tests
python -O -m unittest discover -s tests
python tests/check_notebook_kernel.py
```

داده‌ها ساختگی‌اند. این فصل برای آموزش EDA است، نه استنباط علّی، ارزیابی صنعتی یا ترخیص محصول.
