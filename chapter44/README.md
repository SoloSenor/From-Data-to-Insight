# فصل ۴۴ | طبقه‌بندی و آستانهٔ تصمیم

این بسته احتمال لجستیک، رأی همسایه‌ها، ارزیابی رتبه و سیاست تصمیم‌گیری را روی دادهٔ کاملاً ساختگی جدا می‌کند. هشدار فقط نمایندهٔ درخواست بررسی مجدد در تمرین است، نه تشخیص عیب یا مجوز ترخیص.

از ریشهٔ پوشهٔ استخراج‌شده، در محیط Python 3.11 اجرا کنید:

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m classification_lab data/batches.csv --out-dir regenerated
python -m examples.standalone.01
python -m unittest discover -s tests
```

خروجی مرجع:

```text
Selected threshold: 0.25
selected: cost=55, alerts=32, missed=7
default: cost=75, alerts=17, missed=12
never_alert: cost=156, alerts=0, missed=26
```

دفترچهٔ `notebooks/44-classification.ipynb` را با مسیر کاری ریشهٔ فصل اجرا کنید. برای بررسی کرنل تازه، وابستگی‌های `requirements-qa.txt` را نصب و `python tests/check_notebook_kernel.py` را اجرا کنید. نمونه‌های مستقل آماده‌سازی لازم را در خود دارند؛ قطعه‌های متن به بلوک آماده‌سازی ابتدای فصل تکیه می‌کنند.

`outputs/report.json` شبکهٔ اعتبارسنجی، هزینه و شاخص‌ها را دارد؛ `outputs/predictions.csv` امتیاز و تصمیم هر ردیف آزمون را دارد و `outputs/preview.png` منحنی‌های ROC و PR را نشان می‌دهد. برای بازسازی CSV ورودی از `python data/make_fixture.py` استفاده کنید.
