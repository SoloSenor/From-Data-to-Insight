### خطاهای عمدی

نمونهٔ اول هر جفت را به‌عنوان راه‌حل به کار نبرید.

### خطای X01. تقسیم بر صفر

FNR بدون مثبت واقعی را نامعین گزارش کنید.

نمونهٔ نادرست:

```python
print(0/0)
```

```text
Exception type: ZeroDivisionError
```


نسخهٔ اصلاح‌شده:

```python
print(counts([0], [0])["fnr"])
```

```text
None
```


### خطای X02. جابه‌جایی صورت و مخرج

مخرج FNR همهٔ مثبت‌های واقعی است، نه ردیف‌ها.

نمونهٔ نادرست:

```python
print(round(39/180, 3))
```

```text
0.217
```


نسخهٔ اصلاح‌شده:

```python
print(round(39/83, 3))
```

```text
0.47
```


### خطای X03. نابرابریِ طول بردارها

برچسب و تصمیم باید هم‌تراز باشند.

نمونهٔ نادرست:

```python
print(counts([1, 0], [1]))
```

```text
Exception type: ValueError
```


نسخهٔ اصلاح‌شده:

```python
print(counts([1, 0], [1, 0])["tp"])
```

```text
1
```


### خطای X04. مقیاس نادرستِ سهم

سیگموید را بعد از جمعِ امتیاز خام اعمال کنید.

نمونهٔ نادرست:

```python
b, t = local_terms(model, xa[:1])
print(round(float((1/(1+np.exp(-t))).sum()), 3))
```

```text
2.262
```


نسخهٔ اصلاح‌شده:

```python
b, t = local_terms(model, xa[:1])
print(round(1/(1+np.exp(-(b+t.sum()))), 3))
```

```text
0.576
```


### خطای X05. تساوی در آستانه

شرط strict ردیف مساوی را جا می‌اندازد.

نمونهٔ نادرست:

```python
print(int(0.5 > THRESHOLD))
```

```text
0
```


نسخهٔ اصلاح‌شده:

```python
print(int(0.5 >= THRESHOLD))
```

```text
1
```


### خطای X06. جایگشت با یک کلاس

در این قرارداد، هر دو کلاس برای ممیزی AP لازم‌اند.

نمونهٔ نادرست:

```python
print(permutation(model, xa, np.zeros(len(xa)), (0,)))
```

```text
Exception type: ValueError
```


نسخهٔ اصلاح‌شده:

```python
print(round(permutation(model, xa, ya, (0,))["mean"], 3))
```

```text
0.203
```


### خطای X07. آلودگی استانداردسازی

استفاده از میانگین کل داده، آینده را وارد مرجع می‌کند.

نمونهٔ نادرست:

```python
print(round(x[:, 0].mean(), 4))
```

```text
-0.0142
```


نسخهٔ اصلاح‌شده:

```python
print(round(model[0].mean_[0], 4))
```

```text
-0.0301
```


### خطای X08. میانگین سادهٔ FNR گروه‌ها

گروه کوچک نباید وزن برابر با گروه بزرگ بگیرد.

نمونهٔ نادرست:

```python
d = [counts(ya[ga == g], pred[ga == g]) for g in sorted(set(ga))]
print(round(np.mean([v["fnr"] for v in d]), 3))
```

```text
0.478
```


نسخهٔ اصلاح‌شده:

```python
print(round(counts(ya, pred)["fnr"], 3))
```

```text
0.47
```


### تمرین‌ها

پیش از دیدن پاسخ، نتیجه را حدس بزنید و سپس آن را اجرا کنید.

- E01 ـ تعداد نمونه‌های مرجع و ممیزی را حساب کنید.

- E02 ـ تعداد ویژگی‌ها را از آرایهٔ مدل بخوانید.

- E03 ـ بررسی کنید جمع سهم‌ها برای پنج ردیف، امتیاز خام را بازسازی می‌کند.

- E04 ـ احتمال پایه در نقطهٔ میانگین را محاسبه کنید.

- E05 ـ تعداد هشدارهای ممیزی را بشمارید.

- E06 ـ تعداد مثبت‌های گروه B را پیدا کنید.

- E07 ـ صورت و مخرج FPR گروه A را نشان دهید.

- E08 ـ اختلاف FNR گروه B و A را تا سه رقم گرد کنید.

- E09 ـ اگر گروهی خالی باشد، نرخ خطای آن چگونه گزارش می‌شود؟

- E10 ـ افت AP پس از جایگشت نویز را محاسبه کنید.

- E11 ـ افت جابه‌جایی جفت را با دو تکرار به‌جای ۲۴ گزارش کنید.

- E12 ـ کدام روز آخرین پیش‌بینی ثبت‌شده است؟

### پاسخ‌های پیشنهادی

### پاسخ E01.

تعداد نمونه‌های مرجع و ممیزی را حساب کنید.

```python
print(len(x[REFERENCE]), len(xa))
```

```text
720 180
```


### پاسخ E02.

تعداد ویژگی‌ها را از آرایهٔ مدل بخوانید.

```python
print(model.n_features_in_)
```

```text
4
```


### پاسخ E03.

بررسی کنید جمع سهم‌ها برای پنج ردیف، امتیاز خام را بازسازی می‌کند.

```python
b, t = local_terms(model, xa[:5])
print(bool(np.allclose(b+t.sum(axis=1), model.decision_function(xa[:5]))))
```

```text
True
```


### پاسخ E04.

احتمال پایه در نقطهٔ میانگین را محاسبه کنید.

```python
print(round(model.predict_proba(model[0].mean_[None, :])[0, 1], 3))
```

```text
0.305
```


### پاسخ E05.

تعداد هشدارهای ممیزی را بشمارید.

```python
print(int(pred.sum()))
```

```text
58
```


### پاسخ E06.

تعداد مثبت‌های گروه B را پیدا کنید.

```python
print(int(ya[ga == "B"].sum()))
```

```text
43
```


### پاسخ E07.

صورت و مخرج FPR گروه A را نشان دهید.

```python
d = counts(ya[ga == "A"], pred[ga == "A"])
print(d["fp"], d["fp"]+d["tn"])
```

```text
13 77
```


### پاسخ E08.

اختلاف FNR گروه B و A را تا سه رقم گرد کنید.

```python
a, b = [counts(ya[ga == g], pred[ga == g]) for g in ("A", "B")]
print(round(b["fnr"] - a["fnr"], 3))
```

```text
0.091
```


### پاسخ E09.

اگر گروهی خالی باشد، نرخ خطای آن چگونه گزارش می‌شود؟

```python
print(counts([], [])["error"])
```

```text
None
```


### پاسخ E10.

افت AP پس از جایگشت نویز را محاسبه کنید.

```python
print(round(permutation(model, xa, ya, (3,))["mean"], 3))
```

```text
0.001
```


### پاسخ E11.

افت جابه‌جایی جفت را با دو تکرار به‌جای ۲۴ گزارش کنید.

```python
print(round(permutation(model, xa, ya, (0, 1), repeats=2)["mean"], 3))
```

```text
0.258
```


### پاسخ E12.

کدام روز آخرین پیش‌بینی ثبت‌شده است؟

```python
_, rows = study("data/batches.csv")
print(rows[-1][0])
```

```text
900
```

