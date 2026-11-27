# فصل ۴۹ | بازتولید و بسته‌بندی پروژه

پروژهٔ نمونه از شمارش‌های ساختگی فصل ۴۸ استفاده می‌کند؛ نتیجه نه ادعای علّی است، نه اعتبارسنجی صنعتی و نه مبنای ترخیص. این بسته برای بازاجرای محلی است و اتصال به هیچ سامانهٔ عملیاتی ندارد.

از ریشهٔ ZIP استخراج‌شده، در Linux/Mac با CPython 3.11:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r runtime-lock.txt
python -m pip check
python -m release_lab verify
MPLBACKEND=Agg python -m report_lab data/inspection.csv --out-dir regenerated
python -m release_lab verify-outputs --out-dir regenerated
python -m unittest discover -s tests
```

برای Windows، ساخت محیط با `py -3.11 -m venv .venv` و فعال‌سازی در PowerShell با `.venv\Scripts\Activate.ps1` انجام می‌شود؛ `MPLBACKEND` لازم نیست چون پروژه خودش `Agg` را انتخاب می‌کند. برابری بایتی میان سیستم‌عامل‌ها تضمین نشده است. جدول وابستگی مستقیم در `requirements.txt` است؛ فایل `runtime-lock.txt` تصویر نسخه‌های وابستگی‌های مستقیم و گذرای اجرای این مثال است، نه قفل دارای هشِ بسته‌های نصب. برای آزمون دفترچه، علاوه بر این‌ها `python -m pip install -r requirements-qa.txt` و سپس `python tests/check_notebook_kernel.py` را اجرا کنید. فایل دفترچه `notebooks/49-reproduction.ipynb` است.

`verify` فقط فایل‌های مشخص‌شده در `manifest.json` را بررسی می‌کند؛ فایل‌های آموزشی و PDF خارج از این فهرست‌اند. هش بیرونی ZIP مربوط به کل فایل تحویلی است. اصالت بسته نیازمند دریافت هش از کانالی مورد اعتماد یا امضای دیجیتال است؛ این فصل سامانهٔ امضا ارائه نمی‌کند. به‌جای دست‌زدن به `outputs/` یا بازسازی مانیفست، اختلاف را ثبت کنید. `freeze` فقط برای ثبت مرجعِ یک نسخهٔ تازه در پوشهٔ آماده‌سازی است و مانیفست موجود را بازنویسی نمی‌کند.

کد وضعیت ابزار: ۰ تطابق؛ ۱ فایل غایب یا متفاوت؛ ۲ ورودی، مانیفست یا اجرای نامعتبر. `verify-outputs` فقط دو خروجی جدید را با مرجع می‌سنجد و جایگزین `verify` نیست.
