# فصل ۳۲: بوت‌استرپ و سنجش عدم‌قطعیت

این بسته شامل نسخهٔ Word با قالب فصل ۱۲، پیش‌نمایش PDF، متن کامل (Markdown و TXT)، خلاصه، دفترچهٔ Jupyter، مثال‌ها و تمرین‌های کارگاه و پروژهٔ داده‌های مصنوعی است. متن درس فارسی است؛ کد و خروجی پایتون انگلیسی و چپ‌به‌راست‌اند.

## اجرای پروژه

با Python 3.11 از ریشهٔ بسته اجرا کنید:

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m bootstrap_lab data/readings.csv --out-dir report-run --seed 32 --reps 10000
```

با تنظیمات پیش‌فرض، `report.json`، `interval-comparison.csv` و `preview.png` متناظر با خروجی‌های مرجع پوشهٔ `outputs` تولید می‌شوند. اگر `--out-dir` به پوشه‌ای با نام فایل‌های مشابه اشاره کند، خروجی‌های هم‌نام بازنویسی می‌شوند؛ برای تمرین از `report-run` استفاده کنید. مثال‌ها را از ریشهٔ بسته با `python -m examples.standalone.01` اجرا کنید. فایل‌های `examples/intentional` آموزشی‌اند و قرار نیست همه بدون خطا اجرا شوند.

## بازبینی

```bash
python -m pip install -r requirements-qa.txt
python -m ipykernel install --user --name python3
python -m unittest discover -s tests
python -O -m unittest discover -s tests
python tests/check_notebook_kernel.py
```

خروجی پروژه فقط آموزشی است: بازهٔ ردیفی ابزار تشخیصی است و هیچ‌یک از بازه‌ها مبنای تصمیم صنعتی، استنباط علّی یا ترخیص محصول نیست. تعداد تکرار بیشتر مشکل نمایندگی داده یا ساختار وابستگی را حل نمی‌کند. نگاشت منابع در `SOURCE-MAP.md` و دامنهٔ آزمون‌ها در `TEST-REPORT.txt` آمده‌اند.
