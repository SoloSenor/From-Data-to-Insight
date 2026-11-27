# فصل ۱۵: تحلیل گروهی و تجمیع

بسته را استخراج کنید و در ریشهٔ پوشهٔ `chapter-15` ترمینال باز کنید. مثال‌ها و پروژه به فصل‌های قبل یا فایل دادهٔ بیرونی نیاز ندارند. محیط مرجع CPython 3.11.16، pandas 2.2.2 و NumPy 1.26.4 روی Linux است.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m examples.standalone.01
python -m by_shift
python -m by_shift data/batches.csv --min-checked 100
python -m unittest discover -s tests -v
python -O -m unittest discover -s tests -v
```

- `chapter-15-fa.docx` و `chapter-15-full-fa.md`: متن کامل، مثال‌ها و پاسخ‌ها.
- `examples/standalone` و `examples/solutions`: مثال‌ها و پاسخ‌های مستقل. نمونه‌ها را با `python -m examples.standalone.26` یا `python -m examples.solutions.e11` از ریشه اجرا کنید. `examples/intentional` فقط شامل خطاهای عمدی است؛ بعضی از آن‌ها بی‌استثنا اجرا می‌شوند، ولی پاسخ نادرست دارند.
- `by_shift` و `data/batches.csv`: پروژه و ورودی ساختگی. `outputs/report.txt` خروجی مرجعِ خط فرمان است.
- `notebooks/15-groupby-aggregation.ipynb`: دفترچهٔ آموزش. از کرنل دارای وابستگی‌های بسته استفاده کنید؛ مسیر جاری هنگام شروع ریشهٔ فصل یا پوشهٔ `notebooks` باشد. صفحهٔ تعاملی مرورگر با این بسته نصب نمی‌شود.
- برای اجرای آزمونِ واقعی دفترچه، `python -m pip install -r requirements-qa.txt` و سپس `python tests/check_notebook_kernel.py` را اجرا کنید. آزمون از کرنل ثبت‌شدهٔ `python3` استفاده می‌کند، که باید همین نسخهٔ pandas را داشته باشد. در محیطی با چند کرنل، پیش از آزمون مشخصات `python3` را با `jupyter kernelspec list` بررسی کنید.
- `qa-results`: شواهد جداگانهٔ اجرای Python، کرنل و بازخوانی Word. برای کنترل تمامیت محتویات، از ریشهٔ بسته `sha256sum -c MANIFEST.sha256` را اجرا کنید. SHA-256 اثبات اصالت ناشر نیست.
