# فصل ۴۸ | از یافته تا گزارش و پیشنهاد

پروژه از چهار شمارش کاملاً ساختگی استفاده می‌کند. خلاصهٔ مدیریتی در `chapter-48-summary-fa.md` و گزارش فنی در `technical-report-fa.md` قرار دارد؛ هیچ نتیجه‌ای مبنای ترخیص یا اعتبار صنعتی نیست.

از ریشهٔ بسته، در محیط Python 3.11:

```bash
python -m pip install -r requirements.txt
python -m report_lab data/inspection.csv --out-dir regenerated
python -m examples.standalone.01
python -m unittest discover -s tests
```

برای دفترچه، `requirements-qa.txt` را نصب کنید و `python tests/check_notebook_kernel.py` را اجرا کنید. مسیر کاری دفترچهٔ `notebooks/48-reporting.ipynb` باید ریشهٔ فصل باشد. CSV ورودی یک جدول ثابت تألیفی است؛ مولد جداگانه ندارد. خروجی‌های محاسباتی `report.json` و `preview.png` هستند.
