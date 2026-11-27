# فصل ۲۰ | ادغام و بازآرایی جدول‌ها

نسخهٔ قابل‌ویرایش در `chapter-20-fa.docx`، پیش‌نمایش در `chapter-20-preview-fa.pdf` و متن فارسی در `chapter-20-full-fa.md` و `.txt` است. نوت‌بوک `notebooks/20-joining-and-reshaping.ipynb` مثال‌های فصل را به ترتیب اجرا می‌کند. مثال‌های مستقل، جواب تمرین‌ها و خطاهای عمدی در زیرپوشه‌های جداگانهٔ `examples/` قرار دارند. خطاهای عمدی برای اجرای دسته‌جمعی نیستند.

## اجرای کارگاه از ریشهٔ بسته در Linux

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-qa.txt
python -m ship_join data --out-dir joined-run
python -m unittest discover -s tests -v
python -O -m unittest discover -s tests -v
python tests/check_notebook_kernel.py
```

برای اجرای ابزار بدون آزمون نوت‌بوک، `requirements.txt` کافی است. بررسی نوت‌بوک با کرنل `python3` انجام می‌شود؛ اگر این نام در سیستم شما به محیط دیگری اشاره می‌کند، کرنل محیط مجازی را ثبت یا در رابط نوت‌بوک انتخاب کنید. برای اجرای یک مثال کارگاهی به‌صورت اسکریپت از ریشهٔ بسته، مثلاً `PYTHONPATH=. python examples/standalone/a29.py` را اجرا کنید.

دایرکتوری `--out-dir` نباید از قبل وجود داشته باشد. خروجی تازه را با `outputs/` مقایسه کنید. داده‌ها ساختگی‌اند؛ این بسته ابزار اعتبارسنجی گزارش‌های حمل‌ونقل واقعی یا تصمیم ترخیص محصول نیست.

برای بررسی تمام فایل‌های تحویلی، پیش از اجرای دستورها `sha256sum -c MANIFEST.sha256` را بزنید. گزارش انتشار نهایی به‌صورت فایل جداگانه ارائه می‌شود.
