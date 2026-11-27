# فصل ۴۱ — مهندسی و انتخاب ویژگی

جلد دوم، بخش «طراحی فرایند پیش‌بینی معتبر». Word، PDF و متن فصل در ریشهٔ بسته‌اند. داده‌ها کاملاً ساختگی‌اند؛ این نتایج شاهد علیت یا اعتبار صنعتی نیستند و برای ترخیص محصول کاربرد ندارند.

از ریشهٔ بسته (محیط آزموده‌شده: Python 3.11 و scikit-learn 1.5.1) اجرا کنید:

```bash
python -m pip install -r requirements.txt
python -m feature_lab data/batches.csv --out-dir report-run
python -m unittest discover -s tests -p 'test_*.py'
python -O -m unittest discover -s tests -p 'test_*.py'
```

`python data/make_fixture.py` دادهٔ ساختگی را در `data/batches.csv` بازنویسی می‌کند. خروجی مرجع شامل گزارش JSON، پیش‌بینی‌های CSV و نمودار PNG در `outputs/` است. نمودار سه گزینه را تنها روی اعتبارسنجی مقایسه می‌کند؛ دادهٔ آزمون فقط برای برنده استفاده شده است.

دفترچه: `notebooks/41-features.ipynb`. برای اجرای بررسی با کرنل `python3`:

```bash
python -m pip install -r requirements-qa.txt
python tests/check_notebook_kernel.py
```

در صورت نبود کرنل یا اشاره به محیط دیگر، ابتدا `python -m ipykernel install --user --name python3` را در محیط درست اجرا کنید. مثال‌های مستقل، پاسخ‌ها و خطاهای عمدی در زیرپوشه‌های جداگانهٔ `examples/` هستند.
