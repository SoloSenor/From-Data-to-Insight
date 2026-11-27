### خطاهای عمدی

نمونهٔ اول هر جفت را به‌عنوان راه‌حل به کار نبرید.

### خطای X01. خواندن متن به جای بایت

هش را روی بایت فایل محاسبه کنید.

نمونهٔ نادرست:

```python
p = Path(OUTPUTS[0])
print(hashlib.sha256(p.read_text().strip().encode()).hexdigest() ==
      read_manifest(root)[OUTPUTS[0]]["sha256"])
```

```text
False
```


نسخهٔ اصلاح‌شده:

```python
print(fingerprint(OUTPUTS[0]) == read_manifest(root)[OUTPUTS[0]])
```

```text
True
```


### خطای X02. مرجع به جای اجرای تازه

کنترل از خود مرجع بازاجرا نیست.

نمونهٔ نادرست:

```python
print(not verify_outputs(root, "outputs"))
```

```text
True
```


نسخهٔ اصلاح‌شده:

```python
with TemporaryDirectory() as temp:
    print(bool(verify_outputs(root, temp)))
```

```text
True
```


### خطای X03. نادیده‌گرفتن مقدار خروج

موفقیت خود فرایند را صریح بخوانید.

نمونهٔ نادرست:

```python
p = subprocess.run([sys.executable, "-m", "release_lab", "verify"],
                   capture_output=True, text=True)
print(bool(p.stdout))
```

```text
True
```


نسخهٔ اصلاح‌شده:

```python
p = subprocess.run([sys.executable, "-m", "release_lab", "verify"],
                   capture_output=True, text=True)
print(p.returncode == 0)
```

```text
True
```


### خطای X04. تساوی سخت اعشار

برای مقایسهٔ تحلیلی تحمل مشخص انتخاب کنید.

نمونهٔ نادرست:

```python
print(report["fixed_mix_change_pp"] == 2.0)
```

```text
False
```


نسخهٔ اصلاح‌شده:

```python
print(math.isclose(report["fixed_mix_change_pp"], 2, abs_tol=1e-12))
```

```text
True
```


### تمرین‌ها

پیش از دیدن پاسخ، نتیجه را حدس بزنید و سپس آن را اجرا کنید.

- E01 ـ اندازهٔ مجموعهٔ خروجی‌ها را بنویسید.

- E02 ـ کنترل کنید خود مانیفست در فهرست اثر انگشت نباشد.

- E03 ـ بخوانید اندازهٔ PNG مرجع مثبت است یا نه.

- E04 ـ فقط نام فایل CSV ورودی را چاپ کنید.

- E05 ـ کپی JSON را بدون PNG کنترل کنید و فایل نارسیده را بیابید.

- E06 ـ درجهٔ اطمینان ثبت‌شده را بازیابی کنید.

### پاسخ‌های پیشنهادی

### پاسخ E01.

اندازهٔ مجموعهٔ خروجی‌ها را بنویسید.

```python
print(len(OUTPUTS))
```

```text
2
```


### پاسخ E02.

کنترل کنید خود مانیفست در فهرست اثر انگشت نباشد.

```python
print("manifest.json" not in ARTIFACTS)
```

```text
True
```


### پاسخ E03.

بخوانید اندازهٔ PNG مرجع مثبت است یا نه.

```python
print(fingerprint(OUTPUTS[1])["bytes"] > 0)
```

```text
True
```


### پاسخ E04.

فقط نام فایل CSV ورودی را چاپ کنید.

```python
print(Path("data/inspection.csv").name)
```

```text
inspection.csv
```


### پاسخ E05.

کپی JSON را بدون PNG کنترل کنید و فایل نارسیده را بیابید.

```python
with TemporaryDirectory() as temp:
    shutil.copy(OUTPUTS[0], temp)
    print(verify_outputs(root, temp)[0])
```

```text
MISSING outputs/preview.png
```


### پاسخ E06.

درجهٔ اطمینان ثبت‌شده را بازیابی کنید.

```python
print(report["uncertainty"]["level"])
```

```text
0.95
```

