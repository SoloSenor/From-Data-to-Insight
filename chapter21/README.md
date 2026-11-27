# فصل ۲۱ | تاریخ، زمان و داده‌های زمانی

متن کامل در `chapter-21-fa.docx`، `chapter-21-preview-fa.pdf` و نسخه‌های متنی `chapter-21-full-fa.md` و `.txt` است. نوت‌بوک `notebooks/21-dates-and-time-series.ipynb` مثال‌ها را به همان ترتیب فصل اجرا می‌کند. تمرین‌های حل‌شده و نمونه‌های عمداً خطادار در زیرپوشه‌های جداگانهٔ `examples/` هستند.

از ریشهٔ بسته در Linux:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-qa.txt
python -m time_audit data --out-dir time-run
python -m unittest discover -s tests -v
python -O -m unittest discover -s tests -v
python tests/check_notebook_kernel.py
```

دایرکتوری خروجی باید جدید باشد؛ نتیجه را با `outputs/` مقایسه کنید. `requirements.txt` برای کارگاه بدون آزمون نوت‌بوک کافی است. منطقه‌های زمانی به دادهٔ IANA محیط اجرا نیاز دارند؛ کرنل `python3` نوت‌بوک باید به محیط نصب وابستگی‌ها اشاره کند. نمونهٔ اجرای مستقل: `PYTHONPATH=. python examples/standalone/a28.py`.

برای بررسی فایل‌های تحویلی، پیش از اجرا `sha256sum -c MANIFEST.sha256` بزنید. گزارش انتشار بیرون از ZIP ارائه می‌شود. داده و قواعد ساختگی‌اند؛ نتیجه برای اعتبارسنجی صنعتی، محاسبهٔ پوشش واقعی یا تصمیم ترخیص محصول نیست.
