# فصل ۱۹ | تکرار، خطا و دادهٔ پرت

متن کامل فارسی در `chapter-19-full-fa.md` و `.txt`، نسخهٔ قابل‌ویرایش در `chapter-19-fa.docx` و پیش‌نمایش در `chapter-19-preview-fa.pdf` است. دفترچهٔ `notebooks/19-repeats-errors-outliers.ipynb` مثال‌های فصل را به ترتیب اجرا می‌کند. پوشهٔ `examples` اسکریپت‌های مستقل، پاسخ تمرین‌ها و خطاهای عمدی را جدا نگه می‌دارد. خطاهای عمدی برای اجرای بی‌وقفهٔ همهٔ فایل‌ها نیستند.

از ریشهٔ همین بسته، در محیط Python 3.11:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-qa.txt
python -m repeat_qc data/lab_events.csv --out-dir audit-run
python -m unittest discover -s tests -v
python -O -m unittest discover -s tests -v
python tests/check_notebook_kernel.py
```

فرمان `source` مخصوص شل‌های سازگار در Linux است. برای اجرای فقط ابزار، `requirements.txt` کافی است. بررسی دفترچه با کرنل محیط مرجع `python3` انجام می‌شود؛ اگر در محیط شما به مفسر دیگری اشاره می‌کند، ابتدا کرنل را در محیط مجازی ثبت کنید. آزمون‌ها را از ریشهٔ بسته اجرا کنید. برای اجرای تک‌اسکریپت از ریشه از `PYTHONPATH=. python examples/standalone/a16.py` استفاده کنید. نمونه‌های دارای خطا ممکن است عمداً با کد خروج غیرصفر پایان یابند.

دایرکتوری `--out-dir` از قبل نباید وجود داشته باشد. خروجی‌ها را با `outputs/` مقایسه کنید. اصطلاح «خط‌مبنا» به نمای تحلیلی بدون کپی و تعارض و با اندازه‌گیری معتبر اشاره دارد؛ موارد پرچم‌دار در آن می‌مانند. سناریوی حساسیت مجوز حذف نیست. داده و قاعده‌ها آموزشی‌اند و ابزار برای ترخیص محصول یا کنترل فرایند اعتبارسنجی نشده است.

در Linux برای بررسی فایل‌های تحویلی پیش از ایجاد پوشه یا فایل‌های اجرایی جدید، `sha256sum -c MANIFEST.sha256` را اجرا کنید. بررسی انتشار پس از استخراج ZIP در گزارش بیرونی `chapter-19-release-report.json` ثبت می‌شود.
