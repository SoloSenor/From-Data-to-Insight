# فصل ۲۴ | طراحی و اجرای تحلیل اکتشافی

این کارگاه از ریشهٔ پوشهٔ فصل اجرا می‌شود. داده‌ها ساختگی‌اند و برای ارزیابی صنعتی یا ترخیص محصول معتبر نیستند. نصب اولیه ممکن است به اینترنت یا مخزن محلی نیاز داشته باشد؛ اجرای کارگاه پس از نصب آفلاین است.

```sh
python -m pip install -r requirements.txt
python -m eda_audit data --out-dir eda-run
```

پوشهٔ `eda-run` باید جدید باشد. برنامه ورودی را بازنویسی نمی‌کند. تعریف ستون‌ها، مخرج‌ها و خروجی‌ها در `data/README-fa.md` آمده است.

- `chapter-24-fa.docx` و `chapter-24-preview-fa.pdf`: متن ویرایش‌پذیر و پیش‌نمایش.
- `chapter-24-full-fa.md` و نسخهٔ TXT: درس‌نامه، مثال‌ها، تمرین‌ها و منابع؛ `chapter-24-summary-fa.md`: خلاصهٔ فصل.
- `notebooks/24-exploratory-analysis.ipynb`: ۳۰ مثال و یک سلول راه‌اندازی. از ریشهٔ فصل یا پوشهٔ `notebooks` اجرا کنید.
- `examples/`: اسکریپت‌های مستقل، راه‌حل‌ها و خطاهای عمدی. اسکریپت‌ها را از ریشهٔ فصل به‌صورت ماژول اجرا کنید؛ برای نمونه، `python -m examples.standalone.01`. اسکریپت‌های خطای عمدی برای اجرای عادی نیستند.
- `outputs/` خروجی مرجع و `qa-results/` شواهد کنترل کیفیت را نگه می‌دارند. `MANIFEST.sha256` فهرست هش فایل‌های بسته است.

```sh
python -m pip install -r requirements-qa.txt
python -m unittest discover -s tests
python -O -m unittest discover -s tests
python tests/check_notebook_kernel.py
```

برای آزمون نوت‌بوک، کرنل `python3` باید به همان وابستگی‌ها دسترسی داشته باشد. آزمون تطبیق تصویری روی محیط مرجع انجام شده است؛ تغییر قلم یا نسخهٔ کتابخانه‌های رندر می‌تواند پیکسل‌های تصویر را عوض کند. فایل DOCX ساختاری بررسی شد؛ Microsoft Word و رابط وب Jupyter آزموده نشدند.
