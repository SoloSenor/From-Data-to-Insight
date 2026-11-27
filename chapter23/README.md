# فصل ۲۳ | دریافت داده با SQL و API

متن درس، کارگاه و آزمون‌ها با الگوی فصل ۱۲ آماده شده‌اند. داده‌ها ساختگی‌اند و برای ارزیابی صنعتی یا ترخیص محصول معتبر نیستند.

## اجرا از ریشهٔ پوشهٔ فصل

محیط استفاده‌شده برای آزمون‌ها Python 3.11 و pandas 2.2.2 بود. نصب اولیهٔ بسته‌ها ممکن است به اینترنت یا مخزن محلی نیاز داشته باشد؛ پس از نصب، خود کارگاه به اینترنت یا کلید API نیاز ندارد. دسترسی به loopback (`127.0.0.1`) برای اجرای سرویس محلی لازم است.

```sh
python -m pip install -r requirements.txt
python -m source_audit data --out-dir sql-api-run
python -m unittest discover -s tests
python -O -m unittest discover -s tests
```

پوشهٔ مقصد باید از قبل وجود نداشته باشد. فایل SQL ورودی یک اسکریپت **مورد اعتماد و همراه بسته** است؛ اسکریپت SQL ناشناس را اجرا نکنید. پروژه نمونهٔ اتصال به API واقعی نیست.

- `chapter-23-fa.docx` و `chapter-23-preview-fa.pdf`: نسخهٔ ویرایش‌پذیر و پیش‌نمایش.
- `chapter-23-full-fa.md` و نسخهٔ TXT: متن کامل؛ `chapter-23-summary-fa.md`: خلاصه.
- `notebooks/23-sql-and-api.ipynb`: ۳۰ مثال همراه یک سلول راه‌اندازی. برای آزمون خودکار آن، پس از نصب `requirements-qa.txt`، دستور `python tests/check_notebook_kernel.py` را اجرا کنید. کرنل `python3` باید به محیط آزمون دسترسی داشته باشد.
- `examples/`: مثال‌ها، پاسخ تمرین‌ها، خطاهای عمدی و کاتالوگ خروجی‌ها. خطاهای عمدی برای اجرای عادی پروژه نیستند.
- `outputs/`: خروجی مرجع؛ `data/README-fa.md`: قرارداد داده.
- `qa-results/`: شواهد اجرای آزمون؛ `MANIFEST.sha256`: هش فایل‌های داخل بسته. در محیط دارای GNU Coreutils، `sha256sum -c MANIFEST.sha256` را در ریشهٔ فصل اجرا کنید.

PDF با LibreOffice تولید شده است. قالب Word از طریق ساختار DOCX بررسی شده است؛ خود Microsoft Word، رابط وب Jupyter و API بیرونی آزموده نشده‌اند.
