# فصل ۴۲ — اعتبارسنجی و تنظیم مدل

متن فصل در نسخه‌های Word و Markdown، دفترچهٔ `notebooks/42-tuning.ipynb`، دادهٔ ساختگی و پروژهٔ `tuning_lab` از ریشهٔ همین بسته در دسترس‌اند. داده برای آموزش است؛ نتیجه نه شاهد علیت است، نه اعتبارسنجی صنعتی و نه مبنای ترخیص محصول.

## اجرای پروژه

دستورها را از ریشهٔ بسته و در محیط Python اجرا کنید. نسخه‌های ارزیابی‌شده در `requirements.txt` و `requirements-qa.txt` ثبت شده‌اند.

```text
python -m pip install -r requirements.txt
python -m tuning_lab data/batches.csv --out-dir report-run
python -m examples.standalone.01
python -m unittest discover -s tests
python -O -m unittest discover -s tests
```

برای کنترل دفترچه با کرنل تازه:

```text
python -m pip install -r requirements-qa.txt
python tests/check_notebook_kernel.py
```

اختیاراً `python data/make_fixture.py` فایل دادهٔ کنار اسکریپت را بازنویسی می‌کند. فایل‌های مرجع پروژه در `outputs/` هستند؛ اجرای عادی به‌طور پیش‌فرض پوشهٔ `report-run/` را می‌سازد. دفترچه به‌صورت پاک و بدون خروجی ذخیره شده است. فایل‌های `examples/intentional/` عمداً استثنا یا نتیجهٔ غلط تولید می‌کنند و اجرای عادی پروژه به آن‌ها وابسته نیست.

گزارش `report.json` شامل مرز هر پنجره، خطای اعتبارسنجی هر نامزد، خط پایه، پارامتر منتخب و نتیجهٔ آزمون است. فایل `test-predictions.csv` پیش‌بینی‌های آزمون را ردیف‌به‌ردیف ثبت می‌کند. خطای علامت‌دار در آن «مشاهده منهای پیش‌بینی» است. نمودار `preview.png` مربوط به اعتبارسنجی است، نه آزمون.
