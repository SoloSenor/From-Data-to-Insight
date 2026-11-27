# فصل ۲۸: تصادف و شبیه‌سازی با پایتون

درس‌نامهٔ کامل در `chapter-28-fa.docx`، `chapter-28-full-fa.md` و `chapter-28-full-fa.txt` است. پیش‌نمایش PDF، خلاصه و نقشهٔ منابع نیز داخل بسته‌اند. همهٔ سناریوها ساختگی‌اند؛ برای تصمیم صنعتی، ادعای علّی یا ترخیص محصول استفاده نشوند.

## اجرای پروژه

ZIP را استخراج کنید. در ریشهٔ `chapter-28` و در محیط مجازی Python 3.11 اجرا کنید:

```bash
python -m pip install -r requirements.txt
python -m simulation_lab data/scenarios.csv --out-dir report-run
```

خروجی‌های مرجع در `outputs/` هستند. برای آزمایش حساسیت، `--seed 58` را به فرمان اضافه کنید؛ برای تغییر تعریف آزمایش، `--throws 2` را جداگانه امتحان کنید. نمونه‌گیری هر سناریو سقف دو میلیون تک‌پرتاب دارد تا اجرای آموزشی به تخصیص حافظهٔ نامحدود نرسد. بازتولید بایت‌به‌بایت نمودار خارج از محیط آزمون تضمین نمی‌شود.

## نوت‌بوک و آزمون

پس از نصب وابستگی‌ها، `notebooks/28-random-simulation.ipynb` را از ریشهٔ فصل یا پوشهٔ `notebooks` باز کنید و به ترتیب اجرا کنید. مثال‌های تکی با فرمانی مانند `python -m examples.standalone.01` از ریشهٔ فصل اجرا می‌شوند. پاسخ‌ها در `examples/solutions` و خطاهای عمدی در `examples/intentional` از مسیر اجرای عادی جدا شده‌اند.

```bash
python -m pip install -r requirements-qa.txt
python -m unittest discover -s tests
python -O -m unittest discover -s tests
python tests/check_notebook_kernel.py
```

نتیجهٔ آزمون‌ها در `qa-results/` و دامنهٔ کنترل کیفیت در `TEST-REPORT.txt` آمده است.
