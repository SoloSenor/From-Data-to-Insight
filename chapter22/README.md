# فصل ۲۲ | خواندن و نوشتن داده در قالب‌های مختلف

متن کامل در `chapter-22-fa.docx`، `chapter-22-preview-fa.pdf`، و فایل‌های `chapter-22-full-fa.md` و `.txt` است. نوت‌بوک `notebooks/22-file-formats.ipynb` مثال‌ها را اجرا می‌کند. پوشهٔ `examples` سه گروه دارد: `standalone`، `solutions` و `intentional`. موارد گروه آخر عمداً شکست می‌خورند یا نتیجهٔ نادرست تولید می‌کنند.

از ریشهٔ بسته در Linux با Python 3.11:

```bash
sha256sum -c MANIFEST.sha256
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-qa.txt
python -m ipykernel install --prefix "$VIRTUAL_ENV" --name python3
python -m format_audit data --out-dir format-run
PYTHONPATH=. python examples/standalone/a28.py
python -m unittest discover -s tests -v
python -O -m unittest discover -s tests -v
python tests/check_notebook_kernel.py
```

برای اجرای کارگاه بدون QA و نوت‌بوک، `requirements.txt` کافی است. در صورت داشتن چند محیط، کرنل نوت‌بوک باید همان محیطی باشد که وابستگی‌ها در آن نصب شده‌اند. `format-run` باید جدید باشد. خروجی مرجع در `outputs/` است. CSV و ردپا را بایت‌به‌بایت و Parquet را بر اساس نوع و مقدار مقایسه کنید؛ برابری باینری بین نسخه‌های متفاوت موتور الزام نیست. اجرای ناموفق هنگام نوشتن ممکن است پوشهٔ خروجی جزئی باقی بگذارد؛ آن را تحویل ندهید. دادهٔ خام را تغییر ندهید.

همهٔ داده‌ها و قواعد کارگاه ساختگی و آموزشی‌اند؛ برای تأیید صنعتی یا ترخیص محصول نیستند. گزارش انتشار جدا از ZIP ارائه می‌شود.
