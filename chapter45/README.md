# فصل ۴۵ | درخت و روش‌های تجمیعی

درخت تصمیم، هرس، Bagging، جنگل تصادفی و تقویت گرادیانی با مثال‌های اجرایی و یک پروژهٔ زمانی تدریس می‌شوند. همهٔ داده‌ها و تغییر فرایند ساختگی‌اند. امتیاز مدل نمایندهٔ اولویت بازبینی در این تمرین است و مبنای ترخیص، تشخیص عیب یا استنباط علّی نیست.

از ریشهٔ بستهٔ استخراج‌شده با Python 3.11 اجرا کنید:

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m ensemble_lab data/batches.csv --out-dir regenerated
python -m examples.standalone.01
python -m unittest discover -s tests
```

خروجی مرجع:

```text
Selected: forest
forest test AP: 0.365
logistic test AP: 0.511
```

دفترچهٔ `notebooks/45-ensembles.ipynb` را با مسیر کاری ریشهٔ فصل اجرا کنید. برای کنترل کرنل تازه، وابستگی‌های `requirements-qa.txt` را نصب کنید و `python tests/check_notebook_kernel.py` را اجرا کنید. فایل‌های مستقل بلوک آماده‌سازی را دارند؛ قطعه‌های متن فصل به بلوک آماده‌سازی فصل تکیه می‌کنند.

`outputs/report.json` نتایج و فراوانی کلاس مثبت، `outputs/predictions.csv` احتمال‌های ردیفی آزمون و `outputs/preview.png` نمودار PR آزمون را دارد. `python data/make_fixture.py` دادهٔ ورودی همراه بسته را بازسازی می‌کند و همان فایل را بازنویسی خواهد کرد.
