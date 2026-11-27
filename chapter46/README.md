# فصل ۴۶ | تفسیر مدل و ممیزی خطا

پروژهٔ ساختگی: بازسازی امتیاز لجستیک برای یک ردیف، اهمیت جایگشتی تکی و مشترک، و ممیزی خطا در گروه‌ها. نتایج مبنای ترخیص، اعتبارسنجی صنعتی یا استنباط علّی نیستند.

از ریشهٔ بستهٔ استخراج‌شده، در محیط Python 3.11 اجرا کنید:

```bash
python -m pip install -r requirements.txt
python -m audit_lab data/batches.csv --out-dir regenerated
python -m examples.standalone.01
python -m unittest discover -s tests
```

خروجی مرجع:

```text
Audit AP: 0.763
A: missed=16/38
B: missed=22/43
C: missed=1/2
```

دفترچهٔ `notebooks/46-audit.ipynb` را با مسیر کاری ریشهٔ فصل اجرا کنید. برای کنترل در کرنل تازه، `requirements-qa.txt` را نصب کنید و `python tests/check_notebook_kernel.py` را اجرا کنید. `python data/make_fixture.py` دادهٔ همراه فصل را بازنویسی می‌کند. `outputs/report.json` شامل آستانه، شمارش‌ها، همهٔ افت‌های جایگشتی و سهم‌های محلی است؛ `outputs/predictions.csv` نتایج ممیزی ردیفی و `outputs/preview.png` نمودار مرجع را دارد.
