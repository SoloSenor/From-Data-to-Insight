# فصل ۱۳: محاسبات برداری و پردازش آرایه‌ها

این بسته به فصل قبلی وابسته نیست. بعد از استخراج، ترمینال را در پوشهٔ `chapter-13` باز کنید. محیط مرجع: Python 3.11 و NumPy 1.26.4 روی لینوکس.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m quality_report data/readings.csv
python -m examples.standalone.29
python -m unittest discover -s tests -v
python -O -m unittest discover -s tests -v
```

در PowerShell فعال‌سازی محیط با `.venv\Scripts\Activate.ps1` انجام می‌شود؛ در صورت عدم فعال‌سازی می‌توانید مستقیماً از مفسر داخل محیط استفاده کنید. Windows و macOS در انتشار حاضر آزموده نشده‌اند.

- `chapter-13-fa.docx` و `chapter-13-full-fa.md`: متن فصل، مثال‌ها، تمرین‌ها و پاسخ‌ها.
- `examples/standalone` و `examples/solutions`: فایل‌های نمونه و پاسخ. نمونه‌های وابسته به پروژه را از ریشه با `python -m examples.solutions.e12` یا دستور مشابه اجرا کنید.
- `examples/intentional`: نمونه‌هایی که عمداً استثنا یا جواب نادرست می‌دهند؛ آن‌ها را دسته‌جمعی به‌عنوان اسکریپت عادی اجرا نکنید.
- `quality_report` و `data/readings.csv`: پروژه و دادهٔ ساختگی کنترل کیفیت. بایاس‌ها به ترتیب سربرگ‌اند. خانهٔ خالیِ اندازه‌گیری گمشده است؛ نرخ قبولی فقط از مشاهدات موجود محاسبه می‌شود.
- برای اجرای مستقل بررسی دفترچه، `python -m pip install -r requirements-qa.txt` و سپس `python tests/check_notebook_kernel.py` را اجرا کنید. دفترچهٔ `notebooks/13-vectorized-arrays.ipynb` را با کرنلِ محیطی باز کنید که NumPy در آن نصب است. پوشهٔ جاری کرنل باید پوشهٔ `notebooks` یا ریشهٔ بسته باشد. بسته رابط کاربری Jupyter را نصب نمی‌کند.
- `qa-results` شواهد بررسی را نگه می‌دارد. برای کنترل فایل‌ها از `sha256sum -c MANIFEST.sha256` در محیط دارای این ابزار استفاده کنید.
