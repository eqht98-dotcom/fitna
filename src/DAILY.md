# تحديث فطنة اليومي

## الإعداد
1. `bash src/setup.sh` (ينسخ المصدر إلى /home/claude ويثبّت الحزم).
2. `cd /home/claude/data`.

## الإضافة
كل الإضافات تكون في `daily.json` فقط، وهي قائمة بهذا الشكل:
`{"n": "اسم الفئة", "ic": "أيقونة", "sec": "اسم القسم", "q": [[200, "السؤال؟", "الجواب"], ...]}`
- لإضافة أسئلة لفئة موجودة: اكتب اسمها الحالي كما هو في `bank2/index.json`.
- لفئة جديدة: اختر اسماً جديداً، وأيقونة من: crescent mosque scroll columns globe flag palm pin atom planet heart leaf medal ball pen feather quote chip bulb cup compass star bird fish bug sound mix calc globe2 ruler flask book clock cal. والقسم واحد من أقسام SECTIONS في build.py.
- النقاط: 200 سهل، 400 متوسط (الأغلب)، 600 أصعب قليلاً. الصعوبة عموماً متوسطة.
- كل فئة جديدة تحتاج سؤالين على الأقل في كل مستوى (200/400/600)، والأفضل 40 سؤالاً أو أكثر.
- لا تكرر سؤالاً موجوداً (ابحث في bank2/c*.json).

## الشروط
- كل معلومة تُتحقق من مصدرين موثوقين؛ ما لم يتأكد يُحذف.
- لا شعارات أندية ولا صور محمية، ولا علامة سين جيم أو شعاره أو أسماء وسائله.
- الأسئلة بعربية فصيحة سليمة، وجواب واحد واضح.

## البناء والنشر
```
python3 build.py && cd ../fitna && python3 assemble.py && node --check /tmp/g.js
```
ثم انسخ `site/index.html` و`site/bank` إلى جذر المستودع، وانسخ `data/daily.json` و`data/bank2/index.json` إلى `src/data/`، ثم commit وpush إلى main.
