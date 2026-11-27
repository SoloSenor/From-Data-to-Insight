# فصل ۲۹: احتمال و توزیع‌های موردنیاز

درس‌نامهٔ فارسی در فایل‌های `chapter-29-fa.docx`، `chapter-29-full-fa.md` و `chapter-29-full-fa.txt` قرار دارد. نسخهٔ PDF، خلاصه، تمرین‌ها، مثال‌های مستقل، خطاهای عمدی، نوت‌بوک و پروژه نیز داخل بسته‌اند. کد و خروجی‌ها انگلیسی و ASCII هستند.

## اجرای پروژه

بسته را استخراج کنید. در ریشهٔ فصل و در محیط مجازی Python 3.11 اجرا کنید:

```bash
python -m pip install -r requirements.txt
python -m probability_lab data --out-dir report-run
```

خروجی‌های مرجع در `outputs/` هستند. پروژه با دو فایل ساختگی، اثر نرخ پایه را بر تفسیر هشدار و تفاوت سهم مشاهده‌شده با جرم نظری دوجمله‌ای نشان می‌دهد. این فایل‌ها برای تأیید سامانه، تصمیم صنعتی، استنباط علّی یا ترخیص محصول نیستند. تطابق بایت‌به‌بایت نمودار خارج از محیط آزموده‌شده تضمین نمی‌شود.

## مثال‌ها، نوت‌بوک و کنترل کیفیت

برای دیدن یک مثال، از ریشهٔ فصل `python -m examples.standalone.01` را اجرا کنید. پاسخ تمرین‌ها در `examples/solutions` و موارد عمدی ناموفق یا نادرست در `examples/intentional` هستند. نوت‌بوک `notebooks/29-probability-distributions.ipynb` را از ریشه یا پوشهٔ `notebooks` به ترتیب اجرا کنید.

```bash
python -m pip install -r requirements-qa.txt
python -m unittest discover -s tests
python -O -m unittest discover -s tests
python tests/check_notebook_kernel.py
```

دامنه و نتیجهٔ کنترل‌ها در `TEST-REPORT.txt` و جزئیات در `qa-results/` آمده‌اند.
