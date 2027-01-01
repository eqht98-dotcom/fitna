"""New generated categories (each fact taken only from data already confirmed by two sources).
Exec'd inside build.py after cats / S / ay / NAMES / W / GEO2 / foot exist."""
import random, re, itertools
rnd = random.Random(20261230)
def newcat(n, ic):
    cats.setdefault(n, {'ic': ic, 'q': {}})
def joinA(xs): return ' ثم '.join(xs)

# ---------- religion ----------
newcat('ترتيب السور', 'book')
for _ in range(3000):
    k = rnd.sample(range(1, 115), 4)
    if min(abs(a - b) for a, b in itertools.combinations(k, 2)) < 3: continue
    shown = k[:]
    rnd.shuffle(shown)
    gaps = sorted(k); g = min(b - a for a, b in zip(gaps, gaps[1:]))
    p = 200 if g >= 20 else 400 if max(k) - min(k) > 60 else 600
    add('ترتيب السور', p, 'رتّب هذه السور حسب ترتيبها في المصحف: ' + '، '.join('سورة ' + S[i] for i in shown),
        joinA(f'{S[i]} ({i})' for i in sorted(k)))
for juz, (lo, hi), nm in [('جزء عمّ', (78, 114), 'عمّ'), ('جزء تبارك', (67, 77), 'تبارك')]:
    newcat(juz, 'book')
    rng = range(lo, hi + 1)
    for i in rng:
        add(juz, 200 if i >= 105 or i == 67 else 400, f'كم عدد آيات سورة {S[i]}؟', f'{ay[i-1]} آية')
        add(juz, 400, f'ما ترتيب سورة {S[i]} في المصحف؟', f'السورة رقم {i}')
        if i < 114: add(juz, 400 if i >= 100 else 600, f'ما السورة التي تأتي بعد سورة {S[i]} في المصحف؟', f'سورة {S[i+1]}')
        if i > 1: add(juz, 400 if i >= 100 else 600, f'ما السورة التي تسبق سورة {S[i]} في المصحف؟', f'سورة {S[i-1]}')
        add(juz, 200, f'هل سورة {S[i]} من سور جزء {nm}؟', 'نعم')
    first = 'النبأ' if lo == 78 else 'الملك'
    add(juz, 200, f'ما أول سورة في جزء {nm}؟', f'سورة {S[lo]}')
    add(juz, 200, f'ما آخر سورة في جزء {nm}؟', f'سورة {S[hi]}')
    add(juz, 400, f'كم سورة في جزء {nm}؟', f'{hi - lo + 1} سورة')
    longest = max(rng, key=lambda i: ay[i-1]); shortest = min(rng, key=lambda i: ay[i-1])
    if sum(ay[i-1] == ay[longest-1] for i in rng) == 1: add(juz, 600, f'ما أطول سورة في جزء {nm} من حيث عدد الآيات؟', f'سورة {S[longest]} ({ay[longest-1]} آية)')
    if sum(ay[i-1] == ay[shortest-1] for i in rng) == 1: add(juz, 600, f'ما أقصر سورة في جزء {nm} من حيث عدد الآيات؟', f'سورة {S[shortest]} ({ay[shortest-1]} آيات)')
    for i, j in itertools.combinations(rng, 2):
        if ay[i-1] == ay[j-1]: continue
        x, y = (i, j) if rnd.random() < .5 else (j, i)
        big = i if ay[i-1] > ay[j-1] else j
        add(juz, 400 if abs(ay[i-1] - ay[j-1]) > 10 else 600, f'أيهما أكثر آياتٍ: سورة {S[x]} أم سورة {S[y]}؟', f'سورة {S[big]}')
        add(juz, 400, f'أيهما تأتي أولاً في المصحف: سورة {S[x]} أم سورة {S[y]}؟', f'سورة {S[min(i, j)]}')
    for _ in range(400):
        k = rnd.sample(list(rng), 4); shown = k[:]; rnd.shuffle(shown)
        add(juz, 600, 'رتّب هذه السور حسب ترتيبها في المصحف: ' + '، '.join('سورة ' + S[i] for i in shown), joinA(S[i] for i in sorted(k)))

# ---------- countries (continent + borders must agree in world-countries and GeoNames) ----------
GC = {'AF': 'أفريقيا', 'AS': 'آسيا', 'EU': 'أوروبا', 'OC': 'أوقيانوسيا', 'NA': 'أمريكا الشمالية', 'SA': 'أمريكا الجنوبية'}
def wcont(c):
    if c['cca3'] in ('RUS', 'TUR', 'KAZ', 'AZE', 'GEO', 'ARM', 'CYP', 'EGY'): return None
    r = c['region']
    k = {'Africa': 'AF', 'Asia': 'AS', 'Europe': 'EU', 'Oceania': 'OC'}.get(r)
    if r == 'Americas': k = 'SA' if c['subregion'] == 'South America' else 'NA'
    return k if k and GEO2.get(c['cca3'], {}).get('cont') == k else None
CC = {c['cca3']: c for c in W if c['cca3'] in NAMES and GEO2.get(c['cca3'], {}).get('iso2') == c['cca2']}
CONTOF = {k: wcont(c) for k, c in CC.items()}
BORD = {}
for k, c in CC.items():
    a, b = set(c['borders']), set(GEO2[k].get('nb', []))
    if a == b and a <= set(NAMES): BORD[k] = a
newcat('ما هي الدولة؟', 'globe')
for k, nb in BORD.items():
    ct = CONTOF.get(k)
    if not ct or not nb or len(nb) > 4: continue
    same = [o for o, s in BORD.items() if o != k and s == nb and CONTOF.get(o) == ct]
    if same: continue
    lst = sorted(NAMES[x] for x in nb)
    p = 200 if k in FAMF else 400 if len(nb) >= 2 else 600
    txt = ('تحدّها ' + ' و'.join(lst) + ' فقط') if len(lst) > 1 else f'لا تحدّها برّاً إلا {lst[0]}'
    add('ما هي الدولة؟', p, f'دولة في {GC[ct]} {txt}. ما هي؟', NAMES[k])

newcat('حروف الدول', 'globe')
def first(n):
    n = re.sub(r'^(ال)', '', n)
    return {'أ': 'ا', 'إ': 'ا', 'آ': 'ا'}.get(n[0], n[0])
by = {}
for k, ct in CONTOF.items():
    if ct: by.setdefault((ct, first(NAMES[k])), []).append(NAMES[k])
for (ct, ch), lst in by.items():
    lst = sorted(set(lst))
    if len(lst) > 6: continue
    lbl = 'الألف' if ch == 'ا' else f'«{ch}»'
    add('حروف الدول', 200 if len(lst) >= 4 else 400 if len(lst) >= 2 else 600,
        f'اذكر دولة في {GC[ct]} يبدأ اسمها (بعد «ال» إن وُجدت) بحرف {lbl}.',
        ('أي واحدة من: ' if len(lst) > 1 else '') + '، '.join(lst))
allby = {}
for k in []:
    allby.setdefault(first(NAMES[k]), []).append(NAMES[k])
for ch, lst in allby.items():
    lst = sorted(set(lst))
    if 1 <= len(lst) <= 3:
        lbl = 'الألف' if ch == 'ا' else f'«{ch}»'
        add('حروف الدول', 600, f'كم دولة في العالم يبدأ اسمها (بعد «ال» إن وُجدت) بحرف {lbl}؟ وما هي؟', f'{len(lst)}: ' + '، '.join(lst))

# ---------- reversed words ----------
newcat('كلمات معكوسة', 'mix')
caps = {}
for m in re.finditer(r"([A-Z]{3}):\['([^']+)',\s*(null|'([^']*)')", open('names.js', encoding='utf8').read()):
    if m.group(4): caps[m.group(1)] = m.group(4)
for k in CC:
    n = NAMES[k].replace(' ', '')
    if len(n) < 4 or n == n[::-1]: continue
    p = 200 if len(n) <= 5 else 400 if len(n) <= 8 else 600
    add('كلمات معكوسة', p, f'اقرأ الكلمة بالعكس: «{n[::-1]}». ما الدولة؟', NAMES[k])
    if k in caps and k in CONTOF and CONTOF[k]:
        c2 = caps[k].replace(' ', '')
        if len(c2) >= 4 and c2 != c2[::-1]:
            add('كلمات معكوسة', 400 if len(c2) <= 7 else 600, f'اقرأ الكلمة بالعكس: «{c2[::-1]}». ما العاصمة؟', f'{caps[k]} (عاصمة {NAMES[k]})')
for i in range(1, 115):
    n = S[i].replace(' ', '')
    if len(n) >= 4 and n != n[::-1]:
        add('كلمات معكوسة', 400, f'اقرأ الكلمة بالعكس: «{n[::-1]}». ما السورة؟', f'سورة {S[i]}')

# ---------- ordering (areas confirmed by both sources within 3%) ----------
newcat('ترتيب', 'mix')
AR = {k: c['area'] for k, c in CC.items() if c['area'] and GEO2[k].get('area') and abs(c['area'] - GEO2[k]['area']) / c['area'] < .03 and c['area'] > 5000}
ks = list(AR)
for _ in range(4000):
    k = rnd.sample(ks, 4); v = sorted(k, key=lambda x: -AR[x])
    if any(AR[v[t]] / AR[v[t+1]] < 1.25 for t in range(3)): continue
    shown = k[:]; rnd.shuffle(shown)
    p = 400 if AR[v[0]] / AR[v[3]] > 20 else 600
    add('ترتيب', p, 'رتّب هذه الدول من الأكبر مساحة إلى الأصغر: ' + '، '.join(NAMES[x] for x in shown), joinA(NAMES[x] for x in v))
EL = re.findall(r"'([^']*)'", open('elements.js', encoding='utf8').read())
for _ in range(1500):
    k = rnd.sample(range(1, 93), 4)
    if min(abs(a - b) for a, b in itertools.combinations(k, 2)) < 4: continue
    shown = k[:]; rnd.shuffle(shown)
    add('ترتيب', 600, 'رتّب هذه العناصر حسب العدد الذري من الأصغر إلى الأكبر: ' + '، '.join(EL[i-1] for i in shown), joinA(f'{EL[i-1]} ({i})' for i in sorted(k)))
WC = {}
for p_, q, a in cats['كأس العالم']['q'].values():
    m = re.match(r'أين أقيمت بطولة كأس العالم (\d{4})؟', q)
    if m: WC[int(m.group(1))] = a
yrs = sorted(WC)
for _ in range(600):
    k = rnd.sample(yrs, 4)
    if len({WC[y] for y in k}) < 4: continue
    shown = k[:]; rnd.shuffle(shown)
    add('ترتيب', 600, 'رتّب هذه الدول المستضيفة لكأس العالم من الأقدم استضافة إلى الأحدث: ' + '، '.join(WC[y] for y in shown), joinA(f'{WC[y]} ({y})' for y in sorted(k)))
for _ in range(800):
    k = sorted(rnd.sample(range(10, 1000), 4))
    shown = k[:]; rnd.shuffle(shown)
    add('ترتيب', 200, 'رتّب هذه الأعداد من الأصغر إلى الأكبر: ' + '، '.join(map(str, shown)), joinA(map(str, k)))

# ---------- football ----------
newcat('الكلاسيكو', 'ball')
CL = []
for p_, q, a in foot['الدوري الإسباني']:
    m = re.match(r'ما نتيجة مباراة (ريال مدريد|برشلونة) و(ريال مدريد|برشلونة) على ملعب .* موسم (\d{4}/\d{2})؟', q)
    if m:
        add('الكلاسيكو', 400, q, a); CL.append((m.group(1), m.group(3), a))
if CL:
    w = {'ريال مدريد': 0, 'برشلونة': 0, 'تعادل': 0}
    for home, s, a in CL:
        if a.startswith('تعادل'): w['تعادل'] += 1
        elif 'ريال مدريد' in a: w['ريال مدريد'] += 1
        else: w['برشلونة'] += 1
    s0, s1 = min(s for _, s, _ in CL), max(s for _, s, _ in CL)
    rng_t = f'في الدوري الإسباني بين موسمي {s0} و{s1} (المباريات الموثقة في بنك الأسئلة)'
    add('الكلاسيكو', 600, f'كم مباراة فاز بها ريال مدريد على برشلونة {rng_t}؟', f"{w['ريال مدريد']} مباراة")
    add('الكلاسيكو', 600, f'كم مباراة فاز بها برشلونة على ريال مدريد {rng_t}؟', f"{w['برشلونة']} مباراة")
    add('الكلاسيكو', 600, f'كم مباراة انتهت بالتعادل بين ريال مدريد وبرشلونة {rng_t}؟', f"{w['تعادل']} مباراة")
for p_, q, a in foot['الدوري الإسباني']:
    if re.match(r'^(من بطل|من وصيف) الدوري الإسباني', q): add('الكلاسيكو', 200, q, a)
for p_, q, a in foot['الدوري الإسباني']:
    if any(t in q for t in ('ريال مدريد', 'برشلونة')) and re.match(r'^(من بطل|من وصيف|في أي مركز أنهى (ريال مدريد|برشلونة)|كم نقطة جمع (ريال مدريد|برشلونة)|كم هدفاً سجّل (ريال مدريد|برشلونة))', q):
        add('الكلاسيكو', p_, q, a)

newcat('اسم الدوري', 'ball')
LG = {'الدوري الإنجليزي': 'الدوري الإنجليزي الممتاز', 'الدوري الإسباني': 'الدوري الإسباني', 'الدوري الألماني': 'الدوري الألماني',
      'الدوري الإيطالي': 'الدوري الإيطالي', 'الدوري الفرنسي': 'الدوري الفرنسي'}
import importlib.util as _iu
_sp = _iu.spec_from_file_location('clubs', 'clubs.py'); _cm = _iu.module_from_spec(_sp); _sp.loader.exec_module(_cm)
KNOWN = set(_cm.CLUBS.values())
club_lg = {}
for lg in LG:
    for p_, q, a in foot[lg]:
        m = re.match(r'ما نتيجة مباراة (.+) على ملعب (.+?) في ', q)
        if not m: continue
        pair, home = m.group(1), m.group(2)
        if home in KNOWN and pair.startswith(home + ' و') and pair[len(home) + 2:] in KNOWN:
            for c in (home, pair[len(home) + 2:]): club_lg.setdefault(c, set()).add(lg)
NOTCOUNTRY = {'سوانزي سيتي', 'كارديف سيتي', 'موناكو'}
CTRY = {'الدوري الإنجليزي': 'إنجلترا', 'الدوري الإسباني': 'إسبانيا', 'الدوري الألماني': 'ألمانيا', 'الدوري الإيطالي': 'إيطاليا', 'الدوري الفرنسي': 'فرنسا'}
BIG = {'ريال مدريد', 'برشلونة', 'مانشستر يونايتد', 'ليفربول', 'أرسنال', 'تشيلسي', 'مانشستر سيتي', 'بايرن ميونخ', 'بوروسيا دورتموند', 'يوفنتوس', 'ميلان', 'إنتر ميلان', 'باريس سان جيرمان', 'أتلتيكو مدريد', 'توتنهام هوتسبير', 'نابولي', 'روما', 'مارسيليا', 'ليون'}
for c, ls in club_lg.items():
    if len(ls) != 1: continue
    lg = next(iter(ls))
    p = 200 if c in BIG else 400
    add('اسم الدوري', p, f'إلى أي دوري ينتمي نادي {c}؟', LG[lg])
    if c not in NOTCOUNTRY: add('اسم الدوري', p + 200, f'نادي {c} من أي دولة؟', CTRY[lg])

newcat('ترتيب كروي', 'ball')
pos = {}
for lg in LG:
    for p_, q, a in foot[lg]:
        m = re.match(r'في أي مركز أنهى (.+?) (?:الدوري .+?) موسم (\d{4}/\d{2})؟', q)
        if m: pos.setdefault((lg, m.group(2)), {})[m.group(1)] = int(re.search(r'\d+', a).group())
for (lg, s), d in pos.items():
    teams = list(d)
    if len(teams) < 4: continue
    for _ in range(8):
        k = rnd.sample(teams, 4)
        if len({d[t] for t in k}) < 4: continue
        shown = k[:]; rnd.shuffle(shown)
        srt = sorted(d[t] for t in k); g = min(b - a for a, b in zip(srt, srt[1:]))
        add('ترتيب كروي', 200 if g >= 5 else 400 if g >= 3 else 600, f'رتّب هذه الأندية حسب مركزها النهائي في {LG[lg]} موسم {s}: ' + '، '.join(shown),
            joinA(f'{t} ({d[t]})' for t in sorted(k, key=d.get)))
champ = {}
for lg in LG:
    for p_, q, a in foot[lg]:
        m = re.match(r'من بطل (?:الدوري .+?) موسم (\d{4}/\d{2})؟', q)
        if m: champ.setdefault(lg, {})[m.group(1)] = a
for lg, d in champ.items():
    ss = sorted(d)
    for _ in range(60):
        k = rnd.sample(ss, min(4, len(ss)))
        if len({d[s] for s in k}) < len(k): continue
        shown = [d[s] for s in k]; rnd.shuffle(shown)
        add('ترتيب كروي', 400, f'هذه الأندية توّجت بلقب {LG[lg]} في مواسم مختلفة، رتّبها من الأقدم: ' + '، '.join(shown), joinA(f'{d[s]} ({s})' for s in sorted(k)))
