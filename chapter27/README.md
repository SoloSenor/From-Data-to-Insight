# فصل ۲۷: گزارش اکتشافی و مصورسازی تعاملی

درس‌نامهٔ کامل در `chapter-27-fa.docx` و `chapter-27-full-fa.md` و مرور سریع در `chapter-27-summary-fa.md` است. بسته را ابتدا از ZIP استخراج کنید. دادهٔ نمونه کاملاً ساختگی است و برای ارزیابی صنعتی، ادعای علّی یا ترخیص محصول کاربرد ندارد.

## اجرا از ریشهٔ فصل

با Python 3.11 در یک محیط مجازی فعال اجرا کنید:

```bash
python -m pip install -r requirements.txt
python -m eda_report data --out-dir report-run
```

فایل `report-run/report.html` را در یک مرورگر باز کنید. کتابخانهٔ Plotly در فایل جاسازی شده است. جدول و متن گزارش بدون JavaScript باقی می‌مانند؛ نمودارهای تعاملی به اجرای JavaScript نیاز دارند. `preview.png` برای مرور ثابت و `report-summary.json` برای بررسی برنامه‌ای و بازتولید اعداد است. نسخهٔ مرجع هر سه در `outputs/` قرار دارد.

## کارگاه و کنترل کیفیت

دفترچهٔ `notebooks/27-exploratory-report.ipynb` را از پوشهٔ `notebooks` یا ریشهٔ فصل اجرا کنید. مثال‌های مستقل در `examples/standalone`، پاسخ‌ها در `examples/solutions` و خطاهای آموزشی در `examples/intentional` قرار دارند. برای اجرای مثال تکی از ریشهٔ فصل از `python -m examples.standalone.01` استفاده کنید. خطاهای عمدی بخشی از مسیر عادی دفترچه نیستند.

```bash
python -m pip install -r requirements-qa.txt
python -m unittest discover -s tests
python -O -m unittest discover -s tests
python tests/check_notebook_kernel.py
```

جزئیات ارزیابی انتشار در `TEST-REPORT.txt` و `qa-results/` ثبت شده است.
