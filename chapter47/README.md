# فصل ۴۷ | خوشه‌بندی و کاهش بُعد

پروژهٔ مستقل و کاملاً ساختگی: مقایسهٔ خوشه‌بندی با دادهٔ خام، دادهٔ استانداردشده و تصویر PCA؛ به‌علاوهٔ Ward و DBSCAN به‌عنوان تحلیل توصیفی مرجع. شناسهٔ خوشه برچسب کیفیت یا مبنای ترخیص نیست.

از ریشهٔ بستهٔ استخراج‌شده در محیط Python 3.11 اجرا کنید:

```bash
python -m pip install -r requirements.txt
python -m cluster_lab data/batches.csv --out-dir regenerated
python -m examples.standalone.01
python -m unittest discover -s tests
```

خروجی مرجع اجرای پروژه:

```text
Selected k: 3
raw_kmeans: 0.100
scaled_kmeans: 0.509
pca2_kmeans: 0.469
```

برای اجرای دفترچهٔ `notebooks/47-clustering.ipynb` مسیر کاری را ریشهٔ فصل قرار دهید. برای کنترل کرنل، `requirements-qa.txt` را نصب کنید و `python tests/check_notebook_kernel.py` را اجرا کنید. `python data/make_fixture.py` دادهٔ ساختگی همراه بسته را بازنویسی می‌کند. در `outputs/` گزارش JSON، افرازهای ردیفی و نمودار PCA قرار دارند. شناسه‌ها بین روش‌ها هم‌معنی نیستند.
