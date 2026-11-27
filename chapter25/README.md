# فصل ۲۵ | زیرگروه‌ها، ترکیب جمعیت و متغیرهای پنهان

فصل مستقل است و به نصب فصل‌های قبل وابسته نیست. `chapter-25-fa.docx` متن ویرایش‌پذیر، `chapter-25-preview-fa.pdf` پیش‌نمایش، و فایل‌های MD و TXT متن کامل و خلاصه را در اختیار می‌گذارند. داده‌ها ساختگی‌اند و برای ارزیابی صنعتی یا ترخیص محصول معتبر نیستند.

از ریشهٔ بسته اجرا کنید. پس از نصب وابستگی‌ها، کارگاه به اینترنت نیاز ندارد:

```sh
python -m pip install -r requirements.txt
python -m mix_audit data --out-dir comparison-run
python -m examples.standalone.13
python -m examples.solutions.e06
```

مقصد باید تازه باشد؛ ورودی بازنویسی نمی‌شود. اگر مقایسه با وزن مثبت به گروهی بی‌داده نیاز داشته باشد، کارگاه پیش از ساخت پوشهٔ خروجی خطا می‌دهد. ساختار داده و معنای وزن‌ها در `data/README-fa.md` و شواهد محیط مرجع در `qa-results/` آمده‌اند. نمونه‌های `examples/intentional/` عمداً خطا یا نتیجهٔ نادرست دارند و جدا اجرا می‌شوند.

نوت‌بوک `notebooks/25-group-comparison.ipynb` از ریشه یا پوشهٔ خودش اجرا می‌شود. برای بازآزمایی، کرنل `python3` باید به وابستگی‌های محیط مرجع دسترسی داشته باشد:

```sh
python -m pip install -r requirements-qa.txt
python -m unittest discover -s tests
python -O -m unittest discover -s tests
python tests/check_notebook_kernel.py
sha256sum -c MANIFEST.sha256
```

آزمون تطبیق بایت‌به‌بایت PNG در محیط مرجع انجام شده است؛ نصب قلم یا کتابخانهٔ رندر متفاوت ممکن است پیکسل‌ها را تغییر دهد. فایل DOCX به‌صورت ساختاری کنترل شده؛ Microsoft Word و رابط وب Jupyter آزموده نشده‌اند. هش جایگزین امضای دیجیتال نیست.
