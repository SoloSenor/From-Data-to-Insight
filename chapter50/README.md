# فصل ۵۰ | پروژهٔ جامع و دفاع از تحلیل

تمرین پایانی: «از پرسش تا تحلیل و پیشنهاد قابل‌دفاع». داده کاملاً ساختگی است و هیچ عدد، آستانه یا تصمیمی برای کاربرد صنعتی یا ترخیص معتبر نیست.

از ریشهٔ بستهٔ استخراج‌شده، با Python 3.11 و وابستگی‌های `runtime-lock.txt` (ترجیحاً در محیط مجازی):

```bash
python -m pip install -r runtime-lock.txt
python -m release_lab verify
python -m defense_lab --out-dir regenerated
python -m release_lab verify-outputs --out-dir regenerated
python -m unittest discover -s tests
```

مقصد بازاجرا نباید از قبل وجود داشته باشد. نصب از صفر و برابری بین سیستم‌عامل‌ها شرط تضمین‌شدهٔ این بسته نیست. اجرای دفترچه با `python tests/check_notebook_kernel.py` پس از نصب وابستگی‌های `requirements-qa.txt` انجام می‌شود.

`data/README-fa.md` شناسنامهٔ داده، `data/plan.json` طرح، `technical-report-fa.md` گزارش فنی، `chapter-50-summary-fa.md` یادداشت مدیریتی و `defense-fa.md` برگهٔ دفاع است. مانیفست، فایل‌های اجرایی، شناسنامه، گزارش‌ها و خروجی‌های مرجعِ فهرست‌شده را می‌سنجد؛ هش بیرونی به کل ZIP مربوط است. تطابق هش به معنی اعتبار تحلیل یا احراز هویت ناشر نیست.
