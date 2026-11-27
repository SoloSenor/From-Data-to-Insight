### خطاهای عمدی

نمونهٔ اول هر جفت را به‌عنوان راه‌حل به کار نبرید.

### خطای X01. ماهیت شناسهٔ خوشه

دو افرازِ یکسان با شماره‌های جا‌به‌جا را مستقیم مقایسه نکنید.

نمونهٔ نادرست:

```python
print(np.mean(km.labels_ == (km.labels_+1)%3))
```

```text
0.0
```


نسخهٔ اصلاح‌شده:

```python
print(adjusted_rand_score(km.labels_, (km.labels_+1)%3))
```

```text
1.0
```


### خطای X02. برازش مقیاس‌ساز با آینده

میانگین آماریِ آینده نباید به مدل مرجع برسد.

نمونهٔ نادرست:

```python
print(round(StandardScaler().fit(x).mean_[0], 3))
```

```text
9.091
```


نسخهٔ اصلاح‌شده:

```python
print(round(sc.mean_[0], 3))
```

```text
8.957
```


### خطای X03. سیلوئت تک‌خوشه‌ای

عدد نامعین با صفر متفاوت است.

نمونهٔ نادرست:

```python
from sklearn.metrics import silhouette_score
print(silhouette_score(r, np.zeros(len(r))))
```

```text
Exception type: ValueError
```


نسخهٔ اصلاح‌شده:

```python
print(safe_silhouette(r, np.zeros(len(r))))
```

```text
None
```


### خطای X04. پیش‌بینی Ward

Ward در scikit-learn متد predict ندارد.

نمونهٔ نادرست:

```python
print(AgglomerativeClustering().fit(r).predict(f[:1]))
```

```text
Exception type: AttributeError
```


نسخهٔ اصلاح‌شده:

```python
print(km.predict(f[:1]).shape)
```

```text
(1,)
```


### خطای X05. نویز به جای خوشه

شمارهٔ منفی یک را خوشهٔ چهارم نشمارید.

نمونهٔ نادرست:

```python
d=DBSCAN(eps=.55, min_samples=8).fit_predict(r)
print(len(set(d)))
```

```text
4
```


نسخهٔ اصلاح‌شده:

```python
d=DBSCAN(eps=.55, min_samples=8).fit_predict(r)
print(len(set(d)-{-1}))
```

```text
3
```


### خطای X06. محور در برابر مختصات

ردیف‌های components_ محورند، نه مختصات نمونه‌ها.

نمونهٔ نادرست:

```python
print(pca.components_.shape)
```

```text
(2, 4)
```


نسخهٔ اصلاح‌شده:

```python
print(pca.transform(f).shape)
```

```text
(180, 2)
```


### خطای X07. بازگرداندن واحد با ترتیب غلط

اول PCA و بعد StandardScaler را معکوس کنید.

نمونهٔ نادرست:

```python
print(sc.inverse_transform(pca.transform(f[:1])))
```

```text
Exception type: ValueError
```


نسخهٔ اصلاح‌شده:

```python
print(sc.inverse_transform(pca.inverse_transform(
    pca.transform(f[:1]))).shape)
```

```text
(1, 4)
```


### خطای X08. نشت در انتخاب تعداد

آینده را از مقایسهٔ نهایی به مرحلهٔ انتخاب برنگردانید.

نمونهٔ نادرست:

```python
print(np.argmax([safe_silhouette(f, kmeans(k).fit(r).predict(f))
                 for k in range(2, 7)])+2)
```

```text
3
```


نسخهٔ اصلاح‌شده:

```python
print(choose(x)[1])
```

```text
3
```


### تمرین‌ها

پیش از دیدن پاسخ، نتیجه را حدس بزنید و سپس آن را اجرا کنید.

- E01 ـ روز اول بازهٔ بعدی را از slice استخراج کنید.

- E02 ـ نام ستونی با بیشترین انحراف معیار خام مرجع را پیدا کنید.

- E03 ـ استانداردکردن یک ردیف را دستی بازسازی کنید.

- E04 ـ سیلوئت K-means سه‌خوشه‌ای را در مرجع حساب کنید.

- E05 ـ تعداد اعضای هر خوشه در مرجع را چاپ کنید.

- E06 ـ یک افراز را با خودش بر اساس ARI بسنجید.

- E07 ـ کسر ردیف‌های نویز DBSCAN را بیابید.

- E08 ـ واریانس باقی‌مانده پس از دو مؤلفه را گزارش کنید.

- E09 ـ ثابت کنید وارونگی علامت یک محور فاصله را عوض نمی‌کند.

- E10 ـ وسیع‌ترین سیلوئتِ آینده در کدام نسخه مشاهده شد؟

- E11 ـ یک ردیف آینده را روی فضای چهاربعدی تقریب بزنید و شکل را بخوانید.

- E12 ـ ARI نسخهٔ خام و استاندارد را تا سه رقم گرد کنید.

### پاسخ‌های پیشنهادی

### پاسخ E01.

روز اول بازهٔ بعدی را از slice استخراج کنید.

```python
print(FORWARD.start+1)
```

```text
421
```


### پاسخ E02.

نام ستونی با بیشترین انحراف معیار خام مرجع را پیدا کنید.

```python
print(FEATURES[sc.scale_.argmax()])
```

```text
aux_counter
```


### پاسخ E03.

استانداردکردن یک ردیف را دستی بازسازی کنید.

```python
print(bool(np.allclose((x[0]-sc.mean_)/sc.scale_, r[0])))
```

```text
True
```


### پاسخ E04.

سیلوئت K-means سه‌خوشه‌ای را در مرجع حساب کنید.

```python
print(round(safe_silhouette(r, km.labels_), 3))
```

```text
0.5
```


### پاسخ E05.

تعداد اعضای هر خوشه در مرجع را چاپ کنید.

```python
print(np.bincount(km.labels_).tolist())
```

```text
[133, 145, 142]
```


### پاسخ E06.

یک افراز را با خودش بر اساس ARI بسنجید.

```python
print(adjusted_rand_score(km.labels_, km.labels_))
```

```text
1.0
```


### پاسخ E07.

کسر ردیف‌های نویز DBSCAN را بیابید.

```python
d=DBSCAN(eps=.55, min_samples=8).fit_predict(r)
print(round(np.mean(d == -1), 3))
```

```text
0.114
```


### پاسخ E08.

واریانس باقی‌مانده پس از دو مؤلفه را گزارش کنید.

```python
print(round(1-pca.explained_variance_ratio_.sum(), 3))
```

```text
0.23
```


### پاسخ E09.

ثابت کنید وارونگی علامت یک محور فاصله را عوض نمی‌کند.

```python
a = pca.transform(f[:2])
b = a * [-1, 1]
print(bool(np.isclose(np.linalg.norm(a[1]-a[0]),
                      np.linalg.norm(b[1]-b[0]))))
```

```text
True
```


### پاسخ E10.

وسیع‌ترین سیلوئتِ آینده در کدام نسخه مشاهده شد؟

```python
d = study(x)[0]["forward_silhouette_in_scaled_4d"]
print(max(d, key=d.get))
```

```text
scaled_kmeans
```


### پاسخ E11.

یک ردیف آینده را روی فضای چهاربعدی تقریب بزنید و شکل را بخوانید.

```python
print(pca.inverse_transform(pca.transform(f[:1])).shape)
```

```text
(1, 4)
```


### پاسخ E12.

ARI نسخهٔ خام و استاندارد را تا سه رقم گرد کنید.

```python
print(round(study(x)[0]["raw_scaled_forward_ari"], 3))
```

```text
-0.004
```

