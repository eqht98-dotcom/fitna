"""Merge every source into the final bank, grouped into sections and sub-categories."""
import json, random, itertools, os, re
random.seed(20261220)
LRM = '\u200e'
base = {c['n']: c for c in json.load(open('bank/all_verified.json'))}
foot = json.load(open('football.json'))
cats = {n: {'ic': c['ic'], 'q': {q[1]: q for q in c['q']}} for n, c in base.items()}
cats['رياضات متنوعة'] = cats.pop('رياضة')
for n, qs in foot.items():
    cats[n] = {'ic': 'ball', 'q': {q[1]: q for q in qs}}
cats['كأس العالم']['ic'] = 'cup'
def add(cat, p, q, a): cats[cat]['q'].setdefault(q, [p, q, str(a)])

# ---- Quran: which surah has more verses ----
ay = json.load(open('ayahs.json'))
S = {}
for c in [cats['سور القرآن']]:
    for p, q, a in c['q'].values():
        m = re.match(r'ما السورة رقم (\d+) في ترتيب المصحف؟', q)
        if m: S[int(m.group(1))] = a.replace('سورة ', '')
assert len(S) == 114
FAM = {1, 2, 3, 4, 18, 36, 55, 56, 67, 112, 113, 114, 19, 12}
for i, j in itertools.combinations(range(1, 115), 2):
    if ay[i - 1] == ay[j - 1]: continue
    x, y = (i, j) if random.random() < .5 else (j, i)
    big = i if ay[i - 1] > ay[j - 1] else j
    p = 400 if (i in FAM and j in FAM) or abs(ay[i - 1] - ay[j - 1]) > 100 else 600
    add('سور القرآن', p, f'أيهما أكثر آياتٍ: سورة {S[x]} أم سورة {S[y]}؟', f'سورة {S[big]} ({ay[big - 1]} آية)')

# ---- country positions (centroids; only clear gaps) ----
NAMES = {}
txt = open('names.js', encoding='utf8').read()
for k, n in re.findall(r"([A-Z]{3}):\['([^']+)'", txt): NAMES[k] = n
W = json.load(open('node_modules/world-countries/countries.json'))
# ---- flags: whose flag is this? (ISO code identical in world-countries and GeoNames; images from flag-icons) ----
GEO2 = json.load(open('geo.json'))
FAMF = set('SAU ARE KWT QAT BHR OMN YEM IRQ JOR SYR LBN EGY SDN LBY TUN DZA MAR PSE USA CAN MEX BRA ARG GBR FRA DEU ITA ESP PRT RUS CHN JPN IND PAK TUR IRN IDN AUS ZAF NGA KOR'.split())
MIDF = set('NLD BEL CHE SWE NOR DNK FIN GRC IRL POL UKR AUT CHL COL PER URY ECU VEN CUB THA VNM PHL MYS SGP NZL AFG BGD KAZ UZB ETH KEN SEN CMR GHA MRT SOM DJI COM'.split())
cats['أعلام الدول'] = {'ic': 'flag', 'q': {}}
FLAGSET = set(os.path.splitext(f)[0] for f in os.listdir('node_modules/flag-icons/flags/4x3'))
for c in W:
    k = c['cca3']
    if k not in NAMES or GEO2.get(k, {}).get('iso2') != c['cca2']: continue
    code = c['cca2'].lower()
    if code not in FLAGSET: continue
    p = 200 if k in FAMF else 400 if k in MIDF else 600
    add('أعلام الدول', p, f'[flag:{code}] لمن هذا العلم؟', NAMES[k])
exec(open('image_cats.py', encoding='utf8').read())
exec(open('landmarks.py', encoding='utf8').read())
exec(open('photo_cats.py', encoding='utf8').read())
exec(open('careers.py', encoding='utf8').read())
# ---- Quran order pairs (order confirmed by quran-meta and quran-json) ----
for i, j in itertools.combinations(range(1, 115), 2):
    pass
    x, y = (i, j) if random.random() < .5 else (j, i)
    p = 400 if (i in FAM and j in FAM) or j - i > 40 else 600
    add('سور القرآن', p, f'أيهما تأتي أولاً في ترتيب المصحف: سورة {S[x]} أم سورة {S[y]}؟', f'سورة {S[i]} (رقم {i})')

# ---- elements: melting points ----
EL = re.findall(r"'([^']*)'", open('elements.js', encoding='utf8').read())
PT = json.load(open('node_modules/periodic-table/data.json'))
mp = {e['atomicNumber']: float(e['meltingPoint']) for e in PT if str(e.get('meltingPoint', '')).replace('.', '', 1).isdigit()}
ks = [k for k in mp if k <= 92]
from mendeleev import element as _el
mm = {k: _el(k).melting_point for k in ks}
for i, j in itertools.combinations(ks, 2):
    if abs(mp[i] - mp[j]) < 300 or random.random() > .8: continue
    if mm[i] is None or mm[j] is None or abs(mm[i] - mm[j]) < 300 or (mm[i] > mm[j]) != (mp[i] > mp[j]): continue
    x, y = (i, j) if random.random() < .5 else (j, i)
    hi = i if mp[i] > mp[j] else j
    add('العناصر الكيميائية', 600, f'أيهما أعلى درجةَ انصهار: {EL[x]} أم {EL[y]}؟', EL[hi])
# atomic mass: periodic-table and mendeleev must agree
am = {e['atomicNumber']: float(re.sub(r'[\[\]()].*', '', str(e['atomicMass'])) or 0) for e in PT if e['atomicNumber'] <= 92}
mw = {k: _el(k).atomic_weight for k in am}
for i, j in itertools.combinations(sorted(am), 2):
    if random.random() > .85 or not am[i] or not am[j] or not mw[i] or not mw[j]: continue
    if abs(am[i] - am[j]) < 2 or (am[i] > am[j]) != (mw[i] > mw[j]) or abs(mw[i] - mw[j]) < 2: continue
    x, y = (i, j) if random.random() < .5 else (j, i)
    add('العناصر الكيميائية', 600, f'أيهما أثقل كتلةً ذرية: {EL[x]} أم {EL[y]}؟', EL[i if am[i] > am[j] else j])
# ---- more mental maths (answers computed, then re-checked by verify step) ----
for _ in range(7600):
    a_, b_ = random.randint(11, 99), random.randint(11, 99)
    add('حساب ذهني', 600, f'ما حاصل ضرب {a_} × {b_}؟', a_ * b_)

exec(open('new_cats.py', encoding='utf8').read())
exec(open('space_cat.py', encoding='utf8').read())
# daily additions: daily.json = [{"n": category, "ic": icon, "sec": section name, "q": [[points, question, answer], ...]}]
DAILY = json.load(open('daily.json', encoding='utf-8')) if os.path.exists('daily.json') else []
for c in DAILY:
    cats.setdefault(c['n'], {'ic': c.get('ic', 'star'), 'q': {}})
    for p_, q_, a_ in c['q']: add(c['n'], int(p_), q_, a_)

SECTIONS = [
 ('الدين', 'crescent', '#19c3a6', ['إسلاميات', 'السيرة النبوية', 'سور القرآن', 'ترتيب السور', 'جزء عمّ', 'جزء تبارك']),
 ('التاريخ', 'columns', '#e8964a', ['تاريخ إسلامي', 'تاريخ عالمي']),
 ('الجغرافيا', 'globe', '#3fa7ff', ['جغرافيا', 'أعلام الدول', 'عواصم ودول', 'دول العالم', 'مساحات الدول', 'ما هي الدولة؟', 'حروف الدول', 'شكل الدولة', 'زووم العلم']),
 ('خمّن بالصور', 'pin', '#f472b6', ['خمّن المعلم', 'خمّن الملعب', 'خمّن الأكلة', 'خمّن الحيوان', 'خمّن المدينة', 'خمّن السيارة', 'زووم']),
 ('السعودية والخليج', 'palm', '#2fc46b', ['السعودية', 'الخليج والعرب']),
 ('العلوم', 'atom', '#a084ff', ['علوم', 'عالم الفلك القادم سلطان', 'جسم الإنسان', 'العناصر الكيميائية', 'اختراعات وعلماء']),
 ('عالم الحيوان', 'leaf', '#9bd45a', ['الثدييات', 'الطيور', 'عالم البحار', 'الحشرات والزواحف', 'صغار وأصوات ومساكن', 'حيوانات منوعة']),
 ('الرياضة', 'medal', '#ff6b3d', ['رياضات متنوعة']),
 ('كرة القدم', 'ball', '#e5484d', ['كرة القدم', 'كأس العالم', 'الدوري الإنجليزي', 'الدوري الإسباني', 'الدوري الألماني', 'الدوري الإيطالي', 'الدوري الفرنسي', 'الكلاسيكو', 'اسم الدوري', 'ترتيب كروي', 'مسيرة اللاعب']),
 ('اللغة والأدب', 'pen', '#ffbf2e', ['لغة عربية', 'شعر وأدب', 'أمثال وحكم', 'حروف وتقويم']),
 ('الأرقام والألغاز', 'calc', '#ff5c8a', ['رياضيات وألغاز', 'حساب ذهني', 'أرقام رومانية', 'وحدات وقياسات', 'ترتيب', 'كلمات معكوسة']),
 ('التقنية', 'chip', '#22d3ee', ['تقنية']),
 ('منوعات', 'mix', '#7ea7ff', ['أسئلة عامة']),
]
for c in DAILY:  # new daily categories join their section
    if not any(c['n'] in s[3] for s in SECTIONS):
        sec = [s for s in SECTIONS if s[0] == c.get('sec')] or [s for s in SECTIONS if s[0] == 'منوعات']
        sec[0][3].append(c['n'])
# «أسئلة عامة» = its own questions + every hand-written question outside religion
GEN_FROM = ['تاريخ عالمي', 'جغرافيا', 'عواصم ودول', 'السعودية', 'الخليج والعرب', 'علوم', 'الفضاء والفلك', 'جسم الإنسان', 'حيوانات منوعة', 'رياضات متنوعة', 'كرة القدم', 'لغة عربية', 'شعر وأدب', 'أمثال وحكم', 'تقنية', 'اختراعات وعلماء', 'رياضيات وألغاز', 'الثدييات', 'الطيور', 'عالم البحار', 'الحشرات والزواحف', 'صغار وأصوات ومساكن']
HANDQ = {c['n']: c['q'] for c in json.load(open('hand.json'))}
HANDQ['رياضات متنوعة'] = HANDQ.get('رياضة', [])
for n in GEN_FROM:
    for p, q, a in HANDQ.get(n, []): add('أسئلة عامة', p, q, a)
# plus a curated slice of the verified generated questions, so «أسئلة عامة» covers everything
CURATE = [('أعلام الدول', r''), ('عواصم ودول', r''), ('دول العالم', r'^(ما القارة التي تضم|ما العملة الرسمية في)'),
          ('كأس العالم', r'^(أين أقيمت|من فاز بكأس العالم|من وصيف|كم مرة فاز)|المباراة النهائية'),
          ('الدوري الإنجليزي', r'^من بطل'), ('الدوري الإسباني', r'^من بطل'), ('الدوري الألماني', r'^من بطل'), ('الدوري الإيطالي', r'^من بطل'), ('الدوري الفرنسي', r'^من بطل'),
          ('العناصر الكيميائية', r'^(ما الرمز الكيميائي|ما العنصر الكيميائي الذي رمزه|إلى أي عائلة)'), ('سور القرآن', r'^(كم عدد آيات|ما ترتيب سورة|ما السورة رقم)'),
          ('حساب ذهني', r'^(ما مربع العدد|ما الجذر التربيعي|ما مكعب العدد)'), ('وحدات وقياسات', r'')]
for n, pat in CURATE:
    for p, q, a in list(cats[n]['q'].values()):
        if re.search(pat, q): add('أسئلة عامة', p, q, a)
# ---- boost hand-written categories with verified questions from the data-backed categories ----
ARAB = ['السعودية','الإمارات','الكويت','قطر','البحرين','سلطنة عُمان','اليمن','العراق','الأردن','سوريا','لبنان','فلسطين','مصر','السودان','ليبيا','تونس','الجزائر','المغرب','موريتانيا','الصومال','جيبوتي','جزر القمر']
ALLC = sorted(set(NAMES.values()), key=len, reverse=True)
def countries_in(t):
    out = []
    for n in ALLC:
        if n in t: out.append(n); t = t.replace(n, '¤')
    return out
def boost(dst, src, pat='', only_arab=False):
    for p, q, a in list(cats[src]['q'].values()):
        if pat and not re.search(pat, q): continue
        if only_arab:
            cs = countries_in(q + ' ' + a)
            if not cs or any(c not in ARAB for c in cs): continue
        add(dst, p, q, a)
boost('إسلاميات', 'سور القرآن', r'^(كم عدد آيات|ما ترتيب سورة|ما السورة رقم|هل سورة|ما السورة التي تأتي|ما السورة التي عدد آياتها)')
boost('جغرافيا', 'دول العالم', r'^(ما القارة التي تضم|كم دولة تحدّ|اذكر دولة واحدة|أيّ هذه الدول تقع)')
boost('جغرافيا', 'مساحات الدول', r'^أيّ هذه الدول')
for src in ('عواصم ودول', 'دول العالم', 'أعلام الدول', 'مساحات الدول'): boost('الخليج والعرب', src, only_arab=True)
boost('علوم', 'العناصر الكيميائية', r'^(ما الرمز الكيميائي|ما العنصر الكيميائي الذي رمزه|ما العدد الذري لعنصر|ما العنصر الذي عدده الذري|ما حالة عنصر|إلى أي عائلة)')
boost('كرة القدم', 'كأس العالم', r'^(أين أقيمت|من فاز بكأس العالم|من وصيف|كم مرة فاز)|نصف النهائي|المباراة النهائية|السعودية')
for lg in ('الدوري الإنجليزي', 'الدوري الإسباني', 'الدوري الألماني', 'الدوري الإيطالي', 'الدوري الفرنسي'): boost('كرة القدم', lg, r'^(من بطل|من وصيف|ما الفريق الأكثر تسجيلاً)')
for src in ('الثدييات','الطيور','عالم البحار','الحشرات والزواحف','صغار وأصوات ومساكن'): boost('حيوانات منوعة', src)
boost('رياضيات وألغاز', 'حساب ذهني', r'^(ما مربع العدد|ما الجذر التربيعي|ما مكعب العدد)')
# puzzles computed here and checked by recomputation
from math import gcd
for _ in range(400):
    a0, d = random.randint(2, 40), random.randint(2, 15); seq = [a0 + d * k for k in range(5)]
    add('رياضيات وألغاز', 400, f'ما العدد التالي في المتتالية: {"، ".join(map(str, seq[:4]))}، ...؟', seq[4])
for _ in range(250):
    a0, r = random.randint(1, 6), random.choice([2, 3, 4, 5]); seq = [a0 * r ** k for k in range(5)]
    add('رياضيات وألغاز', 600, f'ما العدد التالي في المتتالية: {"، ".join(map(str, seq[:4]))}، ...؟', seq[4])
for _ in range(300):
    x, y = random.randint(4, 60), random.randint(4, 60)
    if x == y: continue
    add('رياضيات وألغاز', 600, f'ما القاسم المشترك الأكبر للعددين {x} و{y}؟', gcd(x, y))
    add('رياضيات وألغاز', 600, f'ما المضاعف المشترك الأصغر للعددين {x} و{y}؟', x * y // gcd(x, y))
isprime = lambda n: n > 1 and all(n % k for k in range(2, int(n ** .5) + 1))
for n in range(11, 200):
    add('رياضيات وألغاز', 400 if n < 60 else 600, f'هل العدد {n} عدد أولي؟', 'نعم، عدد أولي' if isprime(n) else 'لا، ليس أولياً')
FLAG = {'الدوري الإنجليزي': 'en', 'الدوري الإسباني': 'es', 'الدوري الألماني': 'de', 'الدوري الإيطالي': 'it', 'الدوري الفرنسي': 'fr'}
used = [s for _, _, _, subs in SECTIONS for s in subs]
RETIRED = {'الفضاء والفلك'}  # its questions live on inside «عالم الفلك القادم سلطان»
assert sorted(used) == sorted(set(cats) - RETIRED), set(cats) ^ set(used)
os.makedirs('bank2', exist_ok=True)
OLDID = {}
if os.path.exists('bank2/index.json'):
    for _s in json.load(open('bank2/index.json')):
        for _x in _s['subs']: OLDID[_x['n']] = _x['id']
_next = max(OLDID.values(), default=-1) + 1
idx, total, sid = [], 0, 0
rows = []
for name, ic, col, subs in SECTIONS:
    sec = {'n': name, 'ic': ic, 'c': col, 'subs': []}
    for s in subs:
        if s in OLDID: sid = OLDID[s]
        else: sid = _next; _next += 1; OLDID[s] = sid
        qs = list(cats[s]['q'].values())
        for q in qs: q[2] = q[2].strip()
        json.dump(qs, open(f'bank2/c{sid}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
        sec['subs'].append({'id': sid, 'n': s, 'ic': cats[s]['ic'], 'count': len(qs), **({'f': FLAG[s]} if s in FLAG else {})})
        rows += [(name, s, *q) for q in qs]
        total += len(qs)
    idx.append(sec)
json.dump(idx, open('bank2/index.json', 'w'), ensure_ascii=False)
for sec in idx:
    print(sec['n'], sum(x['count'] for x in sec['subs']), [(x['n'], x['count']) for x in sec['subs']])
print('TOTAL', total)
import csv
with open('/home/claude/fitna/fitna-question-bank.csv', 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f); w.writerow(['القسم', 'الفئة', 'النقاط', 'السؤال', 'الإجابة'])
    for r in rows: w.writerow([r[0], r[1], r[2], r[3], r[4].replace(LRM, '')])
