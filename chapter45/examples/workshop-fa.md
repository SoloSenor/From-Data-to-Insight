### خطاهای عمدی

نمونهٔ اول هر جفت را به‌عنوان راه‌حل به کار نبرید.

### خطای X01. جینی با برچسب خارج از دامنه

تابع آموزشی فقط برچسب دودویی می‌پذیرد.

نمونهٔ نادرست:

```python
print(gini([0, 2]))
```

```text
Exception type: ValueError
```


نسخهٔ اصلاح‌شده:

```python
print(gini([0, 1]))
```

```text
0.5
```


### خطای X02. جینیِ بدون وزن

میانگین سادهٔ فرزندان نابرابر نتیجه را تغییر می‌دهد.

نمونهٔ نادرست:

```python
print(round((gini([0, 0]) + gini([0, 0, 1, 1, 1, 1])) / 2, 3))
```

```text
0.222
```


نسخهٔ اصلاح‌شده:

```python
print(round((2*gini([0, 0]) + 6*gini([0, 0, 1, 1, 1, 1])) / 8, 3))
```

```text
0.333
```


### خطای X03. ورودی یک‌بعدی

یک ردیف باید شکل ماتریس داشته باشد.

نمونهٔ نادرست:

```python
print(fit("tree3").apply(x[540]))
```

```text
Exception type: ValueError
```


نسخهٔ اصلاح‌شده:

```python
print(fit("tree3").apply(x[540:541]).tolist())
```

```text
[13]
```


### خطای X04. بوت‌استرپ بدون جایگزینی

بازچینی کل ردیف‌ها، بوت‌استرپ نیست.

نمونهٔ نادرست:

```python
print(len(set(np.random.default_rng(45).choice(8, 8, replace=False))))
```

```text
8
```


نسخهٔ اصلاح‌شده:

```python
print(len(set(np.random.default_rng(45).choice(8, 8, replace=True))))
```

```text
4
```


### خطای X05. برداشت وارونه از ستون احتمال

کلاس اول در این پروژه صفر است؛ برچسب ستون را بررسی کنید.

نمونهٔ نادرست:

```python
print(int(fit("forest").classes_[0]))
```

```text
0
```


نسخهٔ اصلاح‌شده:

```python
print(int(fit("forest").classes_[1]))
```

```text
1
```


### خطای X06. سنجهٔ رتبه‌بندی بدون دو کلاس

سیاست بسته برای گزارش مشترک AP و AUC هر دو کلاس را لازم می‌داند.

نمونهٔ نادرست:

```python
print(scores([0, 0], [0.1, 0.5]))
```

```text
Exception type: ValueError
```


نسخهٔ اصلاح‌شده:

```python
print(scores([0, 1], [0.1, 0.5])["auc"])
```

```text
1.0
```


### خطای X07. گرد کردن پیش از انتخاب

گرد کردن زودهنگام ممکن است تساوی جعلی بسازد.

نمونهٔ نادرست:

```python
print(choose({"a": {"ap": round(0.842, 2)},
              "b": {"ap": round(0.843, 2)}}))
```

```text
a
```


نسخهٔ اصلاح‌شده:

```python
print(choose({"a": {"ap": 0.842}, "b": {"ap": 0.843}}))
```

```text
b
```


### خطای X08. رتبه‌بندی با برچسب سخت

آستانه‌گذاری اطلاعات رتبه را از بین می‌برد.

نمونهٔ نادرست:

```python
print(round(scores([0, 1], [0, 0])["ap"], 3))
```

```text
0.5
```


نسخهٔ اصلاح‌شده:

```python
print(round(scores([0, 1], [0.1, 0.4])["ap"], 3))
```

```text
1.0
```


### تمرین‌ها

پیش از دیدن پاسخ، نتیجه را حدس بزنید و سپس آن را اجرا کنید.

- E01 ـ جینی چهار منفی و یک مثبت را به دست آورید.

- E02 ـ حجم سه بخش را چاپ کنید.

- E03 ـ تعداد مثبت‌های اعتبارسنجی را بشمارید.

- E04 ـ سقف عمق درخت محدود را از تنظیم مدل بخوانید.

- E05 ـ کمترین اندازهٔ واقعی برگ درخت محدود را بیابید.

- E06 ـ جینیِ ریشهٔ درخت محدود را با جینی دستی مقایسه کنید.

- E07 ـ تعداد مراحل تقویت را از پارامتر مدل بخوانید.

- E08 ـ اختلاف AP اعتبارسنجی درخت محدود و آزاد را حساب کنید.

- E09 ـ اختلاف AP آزمون خط پایه و منتخب را حساب کنید.

- E10 ـ آیا قاعدهٔ انتخاب، برندهٔ ثبت‌شده را بازتولید می‌کند؟

- E11 ـ نرخ مثبت آزمون را از ردیف‌های خروجی حساب کنید.

- E12 ـ Brier آزمون منتخب را از ردیف‌ها بازسازی و تطبیق دهید.

### پاسخ‌های پیشنهادی

### پاسخ E01.

جینی چهار منفی و یک مثبت را به دست آورید.

```python
print(round(gini([0, 0, 0, 0, 1]), 3))
```

```text
0.32
```


### پاسخ E02.

حجم سه بخش را چاپ کنید.

```python
print([s.stop-s.start for s in (TRAIN, VALID, TEST)])
```

```text
[540, 180, 180]
```


### پاسخ E03.

تعداد مثبت‌های اعتبارسنجی را بشمارید.

```python
print(int(y[VALID].sum()))
```

```text
65
```


### پاسخ E04.

سقف عمق درخت محدود را از تنظیم مدل بخوانید.

```python
print(models()["tree3"].max_depth)
```

```text
3
```


### پاسخ E05.

کمترین اندازهٔ واقعی برگ درخت محدود را بیابید.

```python
m = fit("tree3")
print(int(np.unique(m.apply(x[TRAIN]), return_counts=True)[1].min()))
```

```text
12
```


### پاسخ E06.

جینیِ ریشهٔ درخت محدود را با جینی دستی مقایسه کنید.

```python
m = fit("tree3")
print(bool(np.isclose(m.tree_.impurity[0], gini(y[TRAIN]))))
```

```text
True
```


### پاسخ E07.

تعداد مراحل تقویت را از پارامتر مدل بخوانید.

```python
print(models()["boost"].n_estimators)
```

```text
120
```


### پاسخ E08.

اختلاف AP اعتبارسنجی درخت محدود و آزاد را حساب کنید.

```python
r, _, _ = study("data/batches.csv")
v = r["validation"]
print(round(v["tree3"]["ap"] - v["tree_full"]["ap"], 3))
```

```text
0.187
```


### پاسخ E09.

اختلاف AP آزمون خط پایه و منتخب را حساب کنید.

```python
r, names, _ = study("data/batches.csv")
t = r["test"]
print(round(t["logistic"]["ap"] - t[names[0]]["ap"], 3))
```

```text
0.145
```


### پاسخ E10.

آیا قاعدهٔ انتخاب، برندهٔ ثبت‌شده را بازتولید می‌کند؟

```python
r, _, _ = study("data/batches.csv")
print(choose(r["validation"]) == r["selected"])
```

```text
True
```


### پاسخ E11.

نرخ مثبت آزمون را از ردیف‌های خروجی حساب کنید.

```python
_, _, rows = study("data/batches.csv")
print(round(np.mean([r[1] for r in rows]), 3))
```

```text
0.278
```


### پاسخ E12.

Brier آزمون منتخب را از ردیف‌ها بازسازی و تطبیق دهید.

```python
r, names, rows = study("data/batches.csv")
a = np.array(rows)
b = np.mean((a[:, 2] - a[:, 1])**2)
print(bool(np.isclose(b, r["test"][names[0]]["brier"])))
```

```text
True
```

