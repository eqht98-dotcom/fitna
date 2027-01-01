"""«عالم الفلك القادم سلطان»: big space category. Planet figures are NASA Planetary Fact Sheet values;
moons, star names and mission dates are long-settled facts. Exec'd inside build.py (needs cats, add)."""
import random, itertools
R = random.Random(1401)
SN = 'عالم الفلك القادم سلطان'
cats.setdefault(SN, {'ic': 'planet', 'q': {}})
A = lambda p, q, a: add(SN, p, q, a)

# name, diameter km, mean distance from Sun (million km), orbital period (days), sidereal rotation (hours), mass rank (1 = heaviest)
PL = [('عطارد', 4879, 57.9, 88.0, 1407.6, 8), ('الزهرة', 12104, 108.2, 224.7, 5832.5, 6), ('الأرض', 12756, 149.6, 365.2, 23.9, 5),
      ('المريخ', 6792, 228.0, 687.0, 24.6, 7), ('المشتري', 142984, 778.5, 4331, 9.9, 1), ('زحل', 120536, 1432.0, 10747, 10.7, 2),
      ('أورانوس', 51118, 2867.0, 30589, 17.2, 4), ('نبتون', 49528, 4515.0, 59800, 16.1, 3)]
ATTR = [  # (index, higher-is word, question builder for pair, ordering phrase, easy threshold ratio)
    (1, 'أكبر قطراً', 'رتّب هذه الكواكب من الأكبر قطراً إلى الأصغر', 3),
    (2, 'أبعد عن الشمس', 'رتّب هذه الكواكب من الأقرب إلى الشمس إلى الأبعد', 3),
    (3, 'أطول سنةً (دورةً حول الشمس)', 'رتّب هذه الكواكب من الأقصر سنةً إلى الأطول', 4),
]
for (i, word, order, easy) in ATTR:
    for a, b in itertools.combinations(PL, 2):
        x, y = (a, b) if R.random() < .5 else (b, a)
        big = a if a[i] > b[i] else b
        ratio = max(a[i], b[i]) / min(a[i], b[i])
        A(200 if ratio >= easy else 400 if ratio >= 1.4 else 600, f'أيهما {word}: {x[0]} أم {y[0]}؟', big[0])
    asc = i != 1
    for k in (3,):
        for combo in itertools.combinations(PL, k):
            srt = sorted(combo, key=lambda t: t[i], reverse=not asc)
            shown = list(combo); R.shuffle(shown)
            if shown == srt: shown = shown[1:] + shown[:1]
            A(400, order + ': ' + '، '.join(t[0] for t in shown), ' ثم '.join(t[0] for t in srt))
for a, b in itertools.combinations(PL, 2):
    x, y = (a, b) if R.random() < .5 else (b, a)
    fast = a if a[4] < b[4] else b
    if max(a[4], b[4]) / min(a[4], b[4]) > 2: A(400, f'أيهما يدور حول نفسه أسرع: {x[0]} أم {y[0]}؟', f'{fast[0]} (دورته نحو {fast[4]:g} ساعة)')
    heavy = a if a[5] < b[5] else b
    tricky = (a[1] > b[1]) != (a[5] < b[5])
    A(600 if tricky else 400, f'أيهما أكبر كتلةً: {x[0]} أم {y[0]}؟', heavy[0] + (' (مع أنه أصغر حجماً)' if tricky else ''))
for n, d, dist, yr, rot, m in PL:
    A(400, f'كم يوماً أرضياً تقريباً تستغرق دورة {n} حول الشمس؟' if yr < 1000 else f'كم سنة أرضية تقريباً تستغرق دورة {n} حول الشمس؟',
      f'نحو {yr:g} يوماً' if yr < 1000 else f'نحو {yr/365.25:.1f} سنة')
order = [p[0] for p in PL]
for k, n in enumerate(order, 1):
    A(200 if k in (1, 3, 8) else 400, f'ما ترتيب {n} من حيث القرب من الشمس؟', f'الكوكب رقم {k}')
    A(200 if k in (1, 3, 8) else 400, f'ما الكوكب رقم {k} من حيث القرب من الشمس؟', n)
    if k < 8: A(400, f'ما الكوكب الذي يلي {n} مباشرة في البعد عن الشمس؟', order[k])

MOONS = [('آيو', 'المشتري'), ('أوروبا', 'المشتري'), ('غانيميد', 'المشتري'), ('كاليستو', 'المشتري'), ('تيتان', 'زحل'), ('إنسيلادوس', 'زحل'),
         ('ميماس', 'زحل'), ('ريا', 'زحل'), ('يابيتوس', 'زحل'), ('ديون', 'زحل'), ('تيثيس', 'زحل'), ('تريتون', 'نبتون'), ('نيريد', 'نبتون'),
         ('ميراندا', 'أورانوس'), ('تيتانيا', 'أورانوس'), ('أوبيرون', 'أورانوس'), ('أرييل', 'أورانوس'), ('أمبريل', 'أورانوس'),
         ('فوبوس', 'المريخ'), ('ديموس', 'المريخ'), ('شارون', 'بلوتو (الكوكب القزم)')]
for mo, pl in MOONS:
    A(200 if mo in ('فوبوس', 'تيتان', 'آيو', 'غانيميد') else 400 if mo in ('أوروبا', 'كاليستو', 'تريتون', 'ديموس', 'إنسيلادوس', 'شارون') else 600,
      f'حول أي جرم يدور القمر «{mo}»؟', pl)
A(400, 'ما أقمار غاليليو الأربعة التي تدور حول المشتري؟', 'آيو وأوروبا وغانيميد وكاليستو')
A(400, 'ما اسما قمري المريخ؟', 'فوبوس وديموس')
A(600, 'ما الكوكبان اللذان لا يملكان أي قمر؟', 'عطارد والزهرة')

STARS = [('الشعرى اليمانية', 'Sirius', 'الكلب الأكبر'), ('سهيل', 'Canopus', 'القاعدة'), ('السماك الرامح', 'Arcturus', 'العوّاء'),
         ('النسر الواقع', 'Vega', 'القيثارة'), ('النسر الطائر', 'Altair', 'العقاب'), ('منكب الجوزاء', 'Betelgeuse', 'الجبار'),
         ('رِجل الجبار', 'Rigel', 'الجبار'), ('الدبران', 'Aldebaran', 'الثور'), ('قلب العقرب', 'Antares', 'العقرب'),
         ('فم الحوت', 'Fomalhaut', 'الحوت الجنوبي'), ('الذنب', 'Deneb', 'الدجاجة'), ('السماك الأعزل', 'Spica', 'العذراء'),
         ('قلب الأسد', 'Regulus', 'الأسد'), ('العيوق', 'Capella', 'ممسك الأعنة'), ('الشعرى الشامية', 'Procyon', 'الكلب الأصغر')]
for ar, en, con in STARS:
    A(400, f'ما الاسم العربي للنجم المعروف عالمياً باسم {en}؟', ar)
    if False: A(600, f'في أي كوكبة يقع نجم {ar} ({en})؟', f'كوكبة {con}')
A(200, 'ما ألمع نجم في سماء الليل؟', 'الشعرى اليمانية (Sirius)')
A(400, 'ما ثاني ألمع نجم في سماء الليل؟', 'سهيل (Canopus)')
A(400, 'كثير من أسماء النجوم العالمية مثل Aldebaran وAltair وVega أصلها من أي لغة؟', 'اللغة العربية')
A(200, 'ما الكوكبة التي تضم نجمَي منكب الجوزاء ورِجل الجبار؟', 'كوكبة الجبار')

MIS = [('سبوتنيك 1', 1957, 'أول قمر صناعي'), ('فوستوك 1', 1961, 'أول رحلة مأهولة إلى الفضاء'), ('أبولو 11', 1969, 'أول هبوط بشري على القمر'),
       ('فوياجر 1', 1977, 'أبعد مسبار عن الأرض'), ('فايكنغ 1', 1975, 'مسبار هبط على المريخ'), ('تلسكوب هابل', 1990, 'تلسكوب فضائي'),
       ('كاسيني-هويغنز', 1997, 'مهمة إلى زحل'), ('روزيتا', 2004, 'مهمة إلى مذنب'), ('نيو هورايزنز', 2006, 'مهمة إلى بلوتو'),
       ('جونو', 2011, 'مهمة إلى المشتري'), ('مسبار الأمل', 2020, 'أول مسبار عربي إلى المريخ'), ('بيرسيفيرانس', 2020, 'مركبة جوالة على المريخ'),
       ('تلسكوب جيمس ويب', 2021, 'أكبر تلسكوب فضائي'), ('أرتميس 1', 2022, 'رحلة غير مأهولة حول القمر'), ('تشاندرايان 3', 2023, 'هبوط هندي قرب قطب القمر الجنوبي')]
for n, y, d in MIS:
    A(400 if y in (1957, 1961, 1969) else 600, f'في أي عام أُطلقت مهمة «{n}» ({d})؟', f'{y} م')
for a, b in itertools.combinations(MIS, 2):
    if abs(a[1] - b[1]) < 4: continue
    x, y = (a, b) if R.random() < .5 else (b, a)
    first = a if a[1] < b[1] else b
    A(200 if abs(a[1] - b[1]) >= 25 else 400, f'أيهما أُطلقت أولاً: مهمة {x[0]} أم مهمة {y[0]}؟', f'{first[0]} ({first[1]} م)')

# pick-the-extreme among three planets: medium difficulty, many combinations
for (i, big, small) in [(1, 'أكبر قطراً', 'أصغر قطراً'), (2, 'أبعد عن الشمس', 'أقرب إلى الشمس'), (3, 'أطول سنةً', 'أقصر سنةً')]:
    for combo in itertools.combinations(PL, 3):
        shown = list(combo); R.shuffle(shown); names = '، '.join(t[0] for t in shown)
        A(400, f'أي هذه الكواكب {big}: {names}؟', max(combo, key=lambda t: t[i])[0])
        A(400, f'أي هذه الكواكب {small}: {names}؟', min(combo, key=lambda t: t[i])[0])
for n, d, dist, yr, rot, m in PL:
    if n != 'الأرض':
        A(200, f'هل كوكب {n} أكبر من الأرض أم أصغر منها؟', 'أكبر' if d > 12756 else 'أصغر')
        A(200, f'هل كوكب {n} أقرب إلى الشمس من الأرض أم أبعد؟', 'أقرب' if dist < 149.6 else 'أبعد')
for line in open('space_more.txt', encoding='utf-8'):
    if line.strip():
        p_, q, a = line.strip().split('|'); A(int(p_), q, a)
for p_, q, a in list(cats['الفضاء والفلك']['q'].values()):
    A(p_, q, a)
