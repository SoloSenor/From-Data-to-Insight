# فصل ۴۳ | رگرسیون برای پیش‌بینی

هدف: فهم سازوکار مدل خطی، جریمه‌های Ridge و Lasso، و تشخیص شکست پیش‌بینی خارج از دامنهٔ دادهٔ توسعه. داده‌ها کاملاً ساختگی‌اند؛ برای ارزیابی صنعتی، استنباط علّی یا ترخیص محصول استفاده نشوند.

## اجرا

پس از استخراج ZIP، از ریشهٔ همین پوشه در محیط Python 3.11 اجرا کنید:

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m regression_lab data/batches.csv --out-dir regenerated
python -m examples.standalone.01
python -m unittest discover -s tests -p 'test_*.py'
```

خروجی مرجع:

```text
Selected: ridge
Test MAE: 5.651
Baseline MAE: 4.525
```

برای آزمودن دفترچه با کرنل تازه، `python -m pip install -r requirements-qa.txt` و `python tests/check_notebook_kernel.py` را اجرا کنید. فایل `notebooks/43-regression.ipynb` برای اجرا به پوشهٔ ریشهٔ فصل به‌عنوان مسیر کاری نیاز دارد. مثال‌ها و تمرین‌های متن از بلوک راه‌اندازی اول فصل استفاده می‌کنند. نمونه‌های مستقل همان آماده‌سازی را در خود دارند.

`outputs/report.json` شامل اعتبارسنجی، معیارهای آزمون و خط پایه به تفکیک گروه است؛ `outputs/predictions.csv` پیش‌بینی‌ها و خطای علامت‌دار و `outputs/preview.png` نمودار خطا را دارد. اختلاف کوچک اعتبارسنجی Ridge و OLS ادعای برتری پایدار نیست. نتیجهٔ آزمون برای تغییر تصمیم یا انتخاب دوباره استفاده نشده است.
