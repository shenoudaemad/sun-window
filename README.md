# شمس السطح · sun-window

**قارن إنتاج الألواح الشمسية على مدار السنة في ١٦ مدينة مصرية، واعرف تأثير الميل وزاوية الشمس في ديسمبر قبل ما تختار مكان الألواح.**
*Estimate monthly solar output in 16 Egyptian cities, compare panel tilts, and check the winter sun angle before planning a rooftop array.*

[**افتح الأداة · Open the live tool**](https://shenoudaemad.github.io/sun-window/) — ١٦ مدينة مصرية، عربي/إنجليزي، من غير تسجيل ولا API key.

---

## الصور · Screenshots

صور من تشغيل الصفحة نفسها، والرسم البياني محسوب بـ`model.py` من بيانات المدن في المشروع.

**١. الصفحة (عربي) على القاهرة: ١٬٨٠٥ كيلوواط·ساعة لكل كيلوواط مركّب في السنة، وأفضل ميل ٢٦°، وشمس ٢١ ديسمبر ٣٦٫٥°.**

![sun-window running, Cairo, Arabic UI](assets/sun-window-live-ar.png)

**٢. نفس الصفحة لتحت: نافذة الشمس والأرقام الشهرية للمنظومة.**

![sun-window winter sun window and monthly numbers, Arabic UI](assets/sun-window-results-ar.png)

**٣. الرسم البياني: إنتاج ١ كيلوواط في الشهر لأفضل ميل في تلات مدن.**

![sun-window chart: monthly output of 1 kWp at best tilt in three cities](assets/sun-window-chart.png)

## المشكلة في سطر واحد

الناس في مصر بتركّب ألواح شمسية بالتقدير، والأرقام اللي بتتقال ليها («الكيلو بيطلّع ٥ كيلو في اليوم») عمرها ما بتكون محسوبة لمكانها هي ولا لميل اللوح اللي اتركّب فعلًا — والأداة دي بتحسب التلاتة: الإنتاج الشهري، الميل الأمثل، وزاوية الشمس اللي السطح لازم يشوفها في أطول ظل في السنة.

## إيه اللي بتطلعه

1. **الإنتاج**: كيلوواط·ساعة في السنة للمنظومة اللي تكتب حجمها، شهر بشهر.
2. **الميل الأمثل**: الرقم اللي بيطلّع أقصى إنتاج في مدينتك، وقد إيه بتخسر لو ميلت غير كده.
3. **نافذة الشمس**: أعلى ارتفاع للشمس في ٢١ ديسمبر (أطول ظل في السنة)، واتجاه الشمس ٩ص و٣م، والمسافة التقريبية بين الصفوف بدون تظليل عند الظهر الشمسي فقط، لصفوف مواجهة للجنوب على سطح مستوٍ.

## الأرقام لـ١٦ مدينة

`python3 model.py` — من غير أي مكتبة بره البايثون القياسي:

| المدينة | خط العرض | إشعاع أفقي (kWh/m²/سنة) | أفضل ميل | إشعاع على اللوح (kWh/m²/سنة) | الإنتاج (kWh/kWp/سنة) | شمس ديسمبر ظهرًا |
|---|---|---|---|---|---|---|
| الإسكندرية | 31.20 | 1990 | 24° | 2124 | 1699 | 35.3° |
| العريش | 31.13 | 1963 | 24° | 2091 | 1673 | 35.4° |
| مرسى مطروح | 31.35 | 1898 | 23° | 2010 | 1608 | 35.2° |
| بورسعيد | 31.26 | 1956 | 24° | 2089 | 1672 | 35.3° |
| المنصورة | 31.04 | 1950 | 23° | 2071 | 1657 | 35.5° |
| الإسماعيلية | 30.60 | 2142 | 27° | 2344 | 1875 | 36.0° |
| القاهرة | 30.04 | 2086 | 26° | 2256 | 1805 | 36.5° |
| سيوة | 29.20 | 2208 | 27° | 2416 | 1933 | 37.3° |
| المنيا | 28.11 | 2248 | 27° | 2452 | 1961 | 38.4° |
| شرم الشيخ | 27.92 | 2221 | 27° | 2432 | 1945 | 38.6° |
| الغردقة | 27.26 | 2270 | 26° | 2475 | 1980 | 39.3° |
| أسيوط | 27.18 | 2324 | 26° | 2537 | 2030 | 39.4° |
| سوهاج | 26.56 | 2336 | 26° | 2550 | 2040 | 40.0° |
| الأقصر | 25.69 | 2349 | 26° | 2553 | 2042 | 40.9° |
| الخارجة | 25.44 | 2370 | 25° | 2570 | 2056 | 41.1° |
| أسوان | 24.09 | 2384 | 24° | 2564 | 2051 | 42.5° |

أسوان بتطلّع **+٢١٪** أكتر من الإسكندرية، مع إن الميل الأمثل في الاتنين **٢٤°** — خط العرض بينهم بيفرق ٧ درجات والميل لأ. يعني قاعدة «الميل = خط العرض» مش دقيقة في مصر.

## إزاي تشغّلها

```bash
git clone https://github.com/shenoudaemad/sun-window
cd sun-window
python3 -m http.server 8000     # افتح http://localhost:8000
# أو من غير متصفح:
python3 model.py                 # جدول ١٦ مدينة
python3 model.py --lat=31.2 --tilt=25
```

الأداة صفحة واحدة (`index.html` + `solar.js` + `cities.json`)، من غير مكتبات، من غير شبكة بعد ما تفتح، وبتشتغل على أي متصفح.

## الطريقة

1. الإشعاع الأفقي الشهري من **NASA POWER** (معدّل ٢٠٠١–٢٠٢٥، خلية بيانات إقليمية).
2. يوم تمثيلي لكل شهر → معامل الصفاء `Kt = H/H0` (H0 من Duffie & Beckman).
3. تقسيم المباشر/المنتشر بعلاقة **Erbs**.
4. توزيع الإشعاع على ساعات اليوم بنسبة `cos(zenith)`.
5. تحويل للمستوى المائل بموديل **HDKR**.
6. الإجمالي السنوي × نسبة أداء **0.80** = kWh/kWp.

## التحقق

الموديل اتقارن بـ **PVGIS v5.2** (قاعدة SARAH2) على نفس بيانات الإشعاع الداخلة، عشان المقارنة تكون للموديل نفسه مش لمصدر البيانات:

| المدينة | الميل | إشعاع على اللوح — هنا | PVGIS | الفرق |
|---|---|---|---|---|
| القاهرة | 28° | 2399 | 2409 | −0.4% |
| الإسكندرية | 28° | 2287 | 2315 | −1.2% |
| أسوان | 25° | 2639 | 2636 | +0.1% |
| مرسى مطروح | 28° | 2322 | 2330 | −0.3% |

يعني التحويل الهندسي للمستوى المائل مطابق لـ PVGIS في حدود **١٫٢٪**. وكمان `solar.js` (اللي بيشتغل في المتصفح) و`model.py` (اللي بيشتغل في الطرفية) بيدّوا نفس الرقم لـ ١٦ مدينة بفرق أقل من **٠٫٠٣٪**.

بيانات الإشعاع نفسها مختلفة بين المصدرين: NASA POWER بتدي القاهرة ٢٠٨٦ kWh/m²/سنة، وPVGIS-SARAH2 بتدي ٢١٨٧ — فرق **٥٪** بين مصدرين مقبولين. ده فرق في القاهرة بين المصدرين، مش هامش خطأ عام.

## الحدود — بصراحة

- الإشعاع معدّل مناخي لخلية بيانات إقليمية، مش قياس على سطحك. والسنة الفعلية ممكن تختلف.
- نسبة الأداء ٠٫٨٠ بتفترض غبار وحرارة وإنفرتر وأسلاك. الخسائر الفعلية ممكن تختلف.
- **مش داخل الحساب**: ظل المباني والأشجار، تظليل الصفوف لبعضها (بس المسافة المطلوبة بين الصفوف محسوبة)، ميل الأرض، انقطاع الشبكة، ولا كفاءة الإنتاج الفعلية للإنفرتر.
- الحساب المالي مثال تقريبي بأسعار قابلة للتعديل. بيفترض إن كل كيلوواط·ساعة له نفس القيمة، من غير حساب لفرق الاستهلاك والتصدير أو الصيانة.
- الرسم من ٨ صباحًا إلى ٤ عصرًا بالتوقيت الشمسي المحلي، مش توقيت الساعة.

## البيانات والترخيص

- الإشعاع والحرارة: [NASA POWER climatology API](https://power.larc.nasa.gov/api/temporal/climatology/point) — `ALLSKY_SFC_SW_DWN`, `T2M`، community RE، مسحوبة ١٠ ديسمبر ٢٠٢٦.
- التحقق: [PVGIS v5.2](https://re.jrc.ec.europa.eu/pvg_tools/en/) — `MRcalc` و`PVcalc`.
- الترخيص: MIT.

---

# sun-window (English)

**Estimate monthly solar output in 16 Egyptian cities, compare panel tilts, and check the winter sun angle before planning a rooftop array.**

[Open the live tool](https://shenoudaemad.github.io/sun-window/) — 16 Egyptian cities, Arabic and English, no signup, no API key, no build step.

## The problem in one sentence

Rooftop solar in Egypt gets sized on rules of thumb ("a kilowatt makes five units a day") that were never computed for the actual place or the actual tilt — so this computes all three: monthly output, the best tilt, and the sun angle your roof must see on the shortest day of the year.

## What it gives you

1. **Output**: kWh per year for the array size you type, month by month.
2. **Best tilt**: the angle that maximises output at your latitude, and what you lose by choosing another.
3. **The sun window**: the highest the sun gets on 21 December (the longest shadow of the year), the sun's direction at 09:00 and 15:00, and an approximate shade-free row pitch at solar noon only, for south-facing rows on level ground.

## Results for 16 cities

`python3 model.py` — standard library only. See the table above: Aswan produces **21% more** than Alexandria, yet the best tilt is **24° in both** — 7 degrees of latitude apart, same tilt. "Tilt equals latitude" is not a useful rule in Egypt.

## Run it

```bash
git clone https://github.com/shenoudaemad/sun-window
cd sun-window
python3 -m http.server 8000     # open http://localhost:8000
python3 model.py                 # or just the table
python3 model.py --lat=31.2 --tilt=25
```

One page (`index.html` + `solar.js` + `cities.json`), no libraries, no network calls after load.

## Method

NASA POWER monthly horizontal irradiation → clearness index → Erbs diffuse split → irradiance distributed over the day by cos(zenith) → HDKR transposition to the tilted plane → annual total × performance ratio 0.80.

## Validation

Compared against **PVGIS v5.2** (SARAH2) on the *same* input irradiation, so the comparison tests the model, not the data source: Cairo −0.4%, Alexandria −1.2%, Aswan +0.1%, Marsa Matruh −0.3%. The browser model (`solar.js`) and the Python model (`model.py`) agree to better than **0.03%** across all 16 cities.

The two irradiation datasets themselves differ by about **5%** (NASA POWER 2086 vs PVGIS-SARAH2 2187 kWh/m²/yr for Cairo) — that is an example of source sensitivity, not a general error bound.

## Honest limits

Climatological irradiation on a regional grid cell, not a measurement on your roof: actual years and roofs can differ. Performance ratio 0.80 assumes dust, temperature, inverter and wiring losses; actual losses vary. Not modelled: shading from buildings and trees, row-to-row shading (though the required pitch is computed), ground slope, grid outages. The financial example uses editable sample prices and assumes all generation earns the same value per kWh. It does not model self-consumption, export rates, maintenance or degradation. The path shows 08:00 to 16:00 in local solar time, not clock time.

MIT licensed.
