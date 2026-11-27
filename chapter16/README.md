# فصل ۱۶ | رابطهٔ دو متغیر و نمایش‌های چندمتغیره

این بسته مستقل است. Word و PDF فصل را می‌توانید بدون Python بخوانید. دادهٔ فروش ساختگی است؛ هر ردیف یک سفارش است. متن آموزشی فارسی و کد، متن ترمینال و برچسب شکل‌ها انگلیسی‌اند.

## اجرای پروژه از ریشهٔ بستهٔ استخراج‌شده

در محیط Python جداگانه نصب کنید. نسخهٔ مرجع Python 3.11.16 است؛ محیط‌های آزموده‌شده در گزارش کیفیت آمده‌اند.

```bash
python -m pip install -r requirements.txt
python -m sales_rel data/orders.csv --out-dir my-output
```

این فرمان `report.txt` و سه فایل `sales-*.png` تولید می‌کند. در گزارش، `Net_n` تعداد مبلغ‌های ثبت‌شده، `Pair_n` تعداد سفارش‌هایی است که هم تخفیف و هم مبلغ دارند، و `NA` یعنی نتیجه تعریف نشده است. کد و خروجی حاضر برای توصیف فایل‌اند، نه برای استنباط علّی.

## مثال‌ها و کارگاه

مثال‌ها را به صورت ماژول از ریشهٔ بسته اجرا کنید تا `sales_rel` در مسیر import باشد:

```bash
python -m examples.standalone.01
python -m examples.solutions.e10
```

- `examples/standalone`: سی مثال. برخی PNG جدید را در `outputs` می‌سازند.
- `examples/solutions`: دوازده پاسخ. فایل‌ها به مثال‌های قبلی وابسته نیستند.
- `examples/intentional`: هشت مثال عمداً معیوب. سه نمونه استثنا و پنج نمونه خروجی گمراه‌کننده دارند. این‌ها را در جای گزارش استفاده نکنید.
- `notebooks/16-relationships.ipynb`: سی مثال، یک سلول آماده‌سازی و پنج تصویر مرجع. پوشهٔ آغاز کرنل باید ریشهٔ بسته یا `notebooks` باشد. تصویرهای مرجع داخل Markdown ذخیره شده‌اند؛ اجرای مثال‌های رسم، PNG تازه می‌سازد.
- `outputs`: خروجی مرجع پروژه و شکل‌های آموزشی. برای اجرای اولیهٔ پروژه از `my-output` استفاده کنید تا خروجی مرجع بازنویسی نشود.

## بازاجرای کنترل‌ها

```bash
python -m pip install -r requirements-qa.txt
python -m unittest discover -s tests -v
python -O -m unittest discover -s tests -v
python tests/check_notebook_kernel.py
```

آزمون Jupyter خودِ کرنل را اجرا می‌کند، نه رابط وب. کنترل فایل Word بر OOXML و پیش‌نمایش LibreOffice متکی است، نه اجرای Microsoft Word. حالت بهینهٔ Python با `-O` به معنای آزمون کارایی نیست.
