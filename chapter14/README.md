# فصل ۱۴: جبر خطی و شبیه‌سازی در حد نیاز تحلیل

ZIP را استخراج و ترمینال را در ریشهٔ پوشهٔ `chapter-14` باز کنید. محیط مرجع Python 3.11.16 و NumPy 1.26.4 روی لینوکس است. بسته برای اجرا به فصل قبل یا فایل دادهٔ بیرونی نیاز ندارد.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m process_sim --seed 1402
python -m examples.standalone.26
python -m unittest discover -s tests -v
python -O -m unittest discover -s tests -v
```

- `chapter-14-fa.docx` و `chapter-14-full-fa.md`: متن کامل، مثال‌ها و پاسخ‌ها.
- `examples/standalone`، `examples/solutions` و `examples/intentional`: مثال‌ها، پاسخ‌ها و نمونه‌های عمداً ناموفق. نمونه‌های پروژه را از ریشه با `python -m examples.standalone.26` یا دستور مشابه اجرا کنید.
- `process_sim`: مدل و گزارش شبیه‌سازی؛ `outputs/report.txt` خروجی مرجع برای بذر ۱۴۰۲ است، نه دادهٔ واقعی.
- برای کنترل دفترچه، `python -m pip install -r requirements-qa.txt` و سپس `python tests/check_notebook_kernel.py` را اجرا کنید. در رابط Jupyter، دفترچهٔ `notebooks/14-linear-algebra-simulation.ipynb` را با کرنل دارای NumPy باز کنید. پوشهٔ جاری باید `notebooks` یا ریشهٔ فصل باشد. بسته رابط کاربری Jupyter را نصب نمی‌کند.
- `qa-results`: شواهد جداگانهٔ Python، اجرای کرنل و DOCX. با `sha256sum -c MANIFEST.sha256` می‌توانید سلامت محتویات را بررسی کنید.
