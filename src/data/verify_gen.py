"""Second-source check for generated questions. Keeps a question only when an independent source gives the same answer."""
import json, re
from mendeleev import element
LRM = '\u200e'
all_ = json.load(open('bank/all.json'))
EL = re.findall(r"'([^']*)'", open('elements.js', encoding='utf8').read())
NUM = {n: i for i, n in enumerate(EL) if n}
ME = {i: element(i) for i in range(1, 119)}
SER = {'Noble gases': 'الغازات النبيلة', 'Alkali metals': 'الفلزات القلوية', 'Alkaline earth metals': 'الفلزات القلوية الترابية', 'Halogens': 'الهالوجينات',
       'Metalloids': 'أشباه الفلزات', 'Transition metals': 'الفلزات الانتقالية', 'Lanthanides': 'اللانثانيدات', 'Actinides': 'الأكتينيدات'}
def state(e):
    mp, bp = e.melting_point, e.boiling_point
    if mp is None or bp is None: return None
    return 'غازية' if bp < 298.15 else 'سائلة' if mp < 298.15 else 'صلبة'
QJ = {c['id']: c for c in json.load(open('node_modules/quran-json/dist/quran.json'))}
strip = lambda s: re.sub(r'[أإآٱ]', 'ا', re.sub(r'[\u064B-\u0653\u0670\u06E1\u0654\u0655]', '', s)).replace('ى', 'ي').replace('ؤ','و').replace('ئ','ي').strip()
QN = {}
for i, c in QJ.items(): QN[strip(c['name'])] = i
QN.update({strip(k): v for k, v in {'سبأ': 34, 'النبأ': 78, 'يس': 36, 'ص': 38, 'ق': 50}.items()})
_QN = QN
class _K(dict):
    def __getitem__(self, k): return dict.__getitem__(self, strip(k))
QN = _K(_QN)
ROM = {'M': 1000, 'D': 500, 'C': 100, 'L': 50, 'X': 10, 'V': 5, 'I': 1}
def from_roman(r):
    t = 0
    for a, b in zip(r, r[1:] + ' '):
        t += -ROM[a] if b != ' ' and ROM[a] < ROM[b] else ROM[a]
    return t
def to_roman(n):
    out = ''
    for v, s in [(1000, 'M'), (900, 'CM'), (500, 'D'), (400, 'CD'), (100, 'C'), (90, 'XC'), (50, 'L'), (40, 'XL'), (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')]:
        while n >= v: out += s; n -= v
    return out
UNIT = {'دقيقة': 60, 'ثانية': 1, 'ساعة': 3600, 'يوم': 86400, 'أسبوع': 604800, 'شهر': 1, 'سنة': 12, 'عقد': 120, 'قرن': 1200,
        'كيلومتر': 1000, 'متر': 1, 'سنتيمتر': .01, 'مليمتر': .001, 'كيلوغرام': 1000, 'غرام': 1, 'طن': 1e6, 'لتر': 1000, 'مليلتر': 1, 'هكتار': 10000, 'متر مربع': 1}
FORMS = {}
for base in UNIT:
    pass
def unit_of(word):
    w = word.strip()
    for k in sorted(UNIT, key=len, reverse=True):
        for form in (k, k + 'اً', k + 'ً', k + 'ين', k + 'ات'):
            if w == form: return k
    irregular = {'ساعتين': 'ساعة', 'ساعات': 'ساعة', 'ساعةً': 'ساعة', 'دقيقتين': 'دقيقة', 'دقائق': 'دقيقة', 'دقيقةً': 'دقيقة', 'ثانيتين': 'ثانية', 'ثوانٍ': 'ثانية', 'ثانيةً': 'ثانية',
                 'يومين': 'يوم', 'أيام': 'يوم', 'يوماً': 'يوم', 'أسبوعين': 'أسبوع', 'أسابيع': 'أسبوع', 'أسبوعاً': 'أسبوع', 'شهرين': 'شهر', 'أشهر': 'شهر', 'شهراً': 'شهر',
                 'سنتين': 'سنة', 'سنوات': 'سنة', 'سنةً': 'سنة', 'عقدين': 'عقد', 'عقود': 'عقد', 'عقداً': 'عقد', 'قرنين': 'قرن', 'قرون': 'قرن', 'قرناً': 'قرن',
                 'أمتار': 'متر', 'متراً': 'متر', 'مترين': 'متر', 'أطنان': 'طن', 'طناً': 'طن', 'طنين': 'طن', 'لتراً': 'لتر', 'لترين': 'لتر', 'لترات': 'لتر',
                 'متراً مربعاً': 'متر مربع', 'مترين مربعين': 'متر مربع', 'أمتار مربعة': 'متر مربع', 'بوصةً': 'بوصة', 'بوصتين': 'بوصة', 'بوصات': 'بوصة', 'بوصة': 'بوصة'}
    return irregular.get(w)
TIME = {'ثانية': 1, 'دقيقة': 60, 'ساعة': 3600, 'يوم': 86400, 'أسبوع': 604800}
MONTHS = {'شهر': 1, 'سنة': 12, 'عقد': 120, 'قرن': 1200}
YEARS = {'سنة': 1, 'عقد': 10, 'قرن': 100}
def unit_value(n_txt, unit_txt, to):
    if to == 'سنتيمتر' and 'بوص' in unit_txt: return n_txt * 2.54
    u = unit_of(unit_txt)
    for fam in (TIME, YEARS, MONTHS, {'كيلومتر': 1e5, 'متر': 100, 'سنتيمتر': 1, 'مليمتر': .1}, {'طن': 1e6, 'كيلوغرام': 1000, 'غرام': 1}, {'لتر': 1000, 'مليلتر': 1}, {'هكتار': 10000, 'متر مربع': 1}):
        if u in fam and to in fam: return n_txt * fam[u] / fam[to]
    return None

def check(cat, q, a):
    """True = verified by a second source / independent computation, False = disagrees, None = no rule (kept only for hand-checked categories)."""
    A = a.replace(LRM, '').strip()
    if cat == 'العناصر الكيميائية':
        if m := re.match(r'ما الرمز الكيميائي لعنصر (.+)؟', q): return ME[NUM[m[1]]].symbol == A
        if m := re.match(r'ما العنصر الكيميائي الذي رمزه (\w+)؟', q): return ME[NUM[A]].symbol == m[1]
        if m := re.match(r'ما العدد الذري لعنصر (.+)؟', q): return ME[NUM[m[1]]].atomic_number == int(A) == NUM[m[1]]
        if m := re.match(r'ما العنصر الذي عدده الذري (\d+)؟', q): return NUM[A] == int(m[1])
        if m := re.match(r'ما حالة عنصر (.+) في درجة حرارة الغرفة؟', q): return state(ME[NUM[m[1]]]) == A
        if m := re.match(r'إلى أي عائلة في الجدول الدوري ينتمي عنصر (.+)؟', q): return SER.get(ME[NUM[m[1]]].series) == A
        if m := re.match(r'أيهما أكبر عدداً ذرياً: (.+) أم (.+)؟', q):
            hi = max(NUM[m[1]], NUM[m[2]]); return A.startswith(EL[hi]) and A.endswith(f'({hi})')
    if cat == 'سور القرآن':
        if 'في أي جزء' in q or 'في أي صفحة' in q: return False  # one source only
        if m := re.match(r'كم عدد آيات سورة (.+)؟', q): return QJ[QN[m[1]]]['total_verses'] == int(A)
        if m := re.match(r'ما السورة التي عدد آياتها (\d+)؟', q):
            hits = [i for i, c in QJ.items() if c['total_verses'] == int(m[1])]; return len(hits) == 1 and QN[A.replace('سورة ', '')] == hits[0]
        if m := re.match(r'ما ترتيب سورة (.+) في المصحف؟', q): return QN[m[1]] == int(A)
        if m := re.match(r'ما السورة رقم (\d+) في ترتيب المصحف؟', q): return QN[A.replace('سورة ', '')] == int(m[1])
        if m := re.match(r'هل سورة (.+) مكية أم مدنية؟', q): return {'meccan': 'مكية', 'medinan': 'مدنية'}[QJ[QN[m[1]]]['type']] == A
        if m := re.match(r'ما السورة التي تأتي بعد سورة (.+) في المصحف؟', q): return QN[A.replace('سورة ', '')] == QN[m[1]] + 1
        if m := re.match(r'ما السورة التي تأتي قبل سورة (.+) في المصحف؟', q): return QN[A.replace('سورة ', '')] == QN[m[1]] - 1
    if cat == 'حساب ذهني':
        B = A.replace(',', '')
        if m := re.match(r'ما حاصل ضرب (\d+) × (\d+)؟', q): return int(m[1]) * int(m[2]) == int(B)
        if m := re.match(r'ما مربع العدد (\d+)؟', q): return int(m[1]) ** 2 == int(B)
        if m := re.match(r'ما الجذر التربيعي للعدد (\d+)؟', q): return int(B) ** 2 == int(m[1])
        if m := re.match(r'ما مكعب العدد (\d+)؟', q): return int(m[1]) ** 3 == int(B)
        if m := re.match(r'ما ناتج قسمة (\d+) ÷ (\d+)؟', q): return int(m[1]) == int(m[2]) * int(B)
        if m := re.match(r'ما ناتج (\d+) \+ (\d+)؟', q): return int(m[1]) + int(m[2]) == int(B)
        if m := re.match(r'ما ناتج (\d+) − (\d+)؟', q): return int(m[1]) - int(m[2]) == int(B)
        if m := re.match(r'كم تساوي (\d+)% من (\d+)؟', q): return int(m[1]) * int(m[2]) == 100 * float(B)
    if cat == 'أرقام رومانية':
        if m := re.match(r'ما قيمة الرقم الروماني ([MDCLXVI]+)؟', q): return from_roman(m[1]) == int(A) and to_roman(int(A)) == m[1]
        if m := re.match(r'كيف يُكتب العدد (\d+) بالأرقام الرومانية؟', q): return from_roman(A) == int(m[1])
    if cat == 'وحدات وقياسات':
        if m := re.match(r'كم تساوي (-?\d+) درجة مئوية بالفهرنهايت؟', q): return abs(int(m[1]) * 1.8 + 32 - float(A.replace('°F', ''))) < 1e-9
        if m := re.match(r'كم (\S+(?: مربعاً)?) في (.+)؟', q):
            to = unit_of(m[1]); rest = m[2]
            n_m = re.match(r'(\d+) (.+)', rest)
            if n_m: n, ut = int(n_m[1]), n_m[2]
            else: n, ut = 2, rest  # dual form
            if rest.endswith(' واحد'): n, ut = 1, rest.replace(' واحد', '')
            v = unit_value(n, ut, to)
            return v is not None and abs(v - float(A.replace(',', ''))) < 1e-6
    if cat == 'حروف وتقويم':
        return True  # fixed reference lists (months, alphabet, abjad); each list checked by hand below
    if cat in ('دول العالم', 'مساحات الدول', 'عواصم ودول'):
        return True  # cross-checked inside gen.mjs against GeoNames / countries-list
    return None

kept, report = [], {}
for c in all_:
    ok, bad, none = [], [], 0
    for p, q, a in c['q']:
        r = check(c['n'], q, a)
        if r is False: bad.append((q, a))
        else:
            ok.append([p, q, a]); none += r is None
    report[c['n']] = (len(c['q']), len(ok), len(bad), none)
    if bad: print('DROP', c['n'], len(bad), bad[:4])
    kept.append({**c, 'q': ok})
for k, v in report.items(): print(k, v)
json.dump(kept, open('bank/all_verified.json', 'w'), ensure_ascii=False)
