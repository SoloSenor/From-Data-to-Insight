# فصل ۱۲ — از فهرست پایتون تا آرایهٔ NumPy

فایل `chapter-12-fa.docx` برای مطالعه و ویرایش مستقل است. متن کامل در Markdown و TXT و مرور سریع در `chapter-12-summary-fa.md` آمده است. `SOURCE-MAP.md` منابع و `TEST-REPORT.txt` حدود کنترل‌ها را توضیح می‌دهد.

## اجرا از ریشهٔ بسته

```bash
python -m pip install -r requirements.txt
python -m array_report
python -m unittest discover -s tests -v
python -O -m unittest discover -s tests -v
```

محیط مرجع Python 3.11.16 روی Linux با NumPy 1.26.4 است. اگر محیط شما متفاوت است، از محیط مجازی Python 3.11 برای بازتولید استفاده کنید. نمونهٔ پروژه به بسته‌های فصل‌های پیشین نیاز ندارد. اجرای نمونه‌ها باید از ریشهٔ بسته انجام شود؛ برای نمونه‌های واردکنندهٔ پروژه، ماژول را با `-m` اجرا کنید:

```bash
python -m examples.standalone.01
python -m examples.standalone.30
python -m examples.solutions.e11
```

هشت فایل `examples/intentional` آموزشی و عمداً نادرست‌اند؛ اجرای آن‌ها را جدا انجام دهید. شش مورد استثنا ایجاد می‌کنند و دو مورد جواب نادرست می‌دهند. انتظار هر مثال، تمرین و خطا در `examples/catalog.json` ثبت شده است.

## دفترچه و کنترل کرنل

در یک محیط Jupyter موجود، `notebooks/12-numpy-arrays.ipynb` را از ریشه یا پوشهٔ دفترچه باز کنید و سلول‌ها را به ترتیب اجرا کنید. وابستگی‌های کنترل خودکار کرنل جدا هستند:

```bash
python -m pip install -r requirements-qa.txt
python -m ipykernel install --user --name python3
python tests/check_notebook_kernel.py
```

اگر هستهٔ `python3` از پیش ثبت شده، قبل از اجرای دستور ثبت آن بررسی کنید که به همین محیط اشاره کند؛ ثبت مجدد نام یکسان ممکن است پیکربندی فعلی آن نام را جایگزین کند. بازکردن رابط نوت‌بوک در مرورگر به نصب یک رابط مانند JupyterLab نیاز دارد و جزو آزمون ترمینالی این بسته نیست.

## پروژه و داده

`data/orders.csv` نسخهٔ آموزشی ۱۲ سفارش فصل قبل است. برای ورودی دیگر، مسیر CSV را به `python -m array_report` بدهید. واحد همهٔ مبالغ تومان است. مبلغ باقی‌مانده سود نیست. خروجی مرجع در `outputs/report.txt` آمده است. فایل گزارش یک سطر واحد و سپس جدول CSV دارد. در خطای ورودی، دادهٔ خام در پیام عمومی چاپ نمی‌شود و گزارش موفقی تولید نمی‌شود.

## یکپارچگی

در سامانهٔ دارای ابزار `sha256sum`، از ریشهٔ پوشهٔ استخراج‌شده اجرا کنید:

```bash
sha256sum -c MANIFEST.sha256
```

این فهرست همهٔ فایل‌های منتشرشده به‌جز خودش را پوشش می‌دهد. هش امضای دیجیتال نیست.
