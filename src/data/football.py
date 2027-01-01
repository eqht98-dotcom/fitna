"""Football questions from openfootball match data (football.json, worldcup.json)."""
import json, glob, re, sys
from collections import defaultdict
sys.path.insert(0, '/home/claude/data')
from clubs import CLUBS

FJ = '/home/claude/ext/football.json'
WJ = '/home/claude/ext/worldcup.json'
LEAGUES = {'en.1': ('الدوري الإنجليزي', 'الدوري الإنجليزي الممتاز'), 'es.1': ('الدوري الإسباني', 'الدوري الإسباني'),
           'de.1': ('الدوري الألماني', 'الدوري الألماني'), 'it.1': ('الدوري الإيطالي', 'الدوري الإيطالي'), 'fr.1': ('الدوري الفرنسي', 'الدوري الفرنسي')}
BIG = {'ليفربول','آرسنال','تشيلسي','مانشستر سيتي','مانشستر يونايتد','توتنهام هوتسبير','ريال مدريد','برشلونة','أتلتيكو مدريد','بايرن ميونخ','بوروسيا دورتموند','باير ليفركوزن','يوفنتوس','إنتر ميلان','ميلان','نابولي','روما','باريس سان جيرمان','أولمبيك مارسيليا','أولمبيك ليون'}
# known champions, used to check the computed tables
KNOWN = {
 'en.1': {'2010-11': 'مانشستر يونايتد', '2011-12': 'مانشستر سيتي', '2012-13': 'مانشستر يونايتد', '2013-14': 'مانشستر سيتي', '2014-15': 'تشيلسي', '2015-16': 'ليستر سيتي', '2016-17': 'تشيلسي', '2017-18': 'مانشستر سيتي', '2018-19': 'مانشستر سيتي', '2019-20': 'ليفربول', '2020-21': 'مانشستر سيتي', '2021-22': 'مانشستر سيتي', '2022-23': 'مانشستر سيتي', '2023-24': 'مانشستر سيتي', '2024-25': 'ليفربول'},
 'es.1': {'2012-13': 'برشلونة', '2013-14': 'أتلتيكو مدريد', '2014-15': 'برشلونة', '2015-16': 'برشلونة', '2016-17': 'ريال مدريد', '2017-18': 'برشلونة', '2018-19': 'برشلونة', '2019-20': 'ريال مدريد', '2020-21': 'أتلتيكو مدريد', '2021-22': 'ريال مدريد', '2022-23': 'برشلونة', '2023-24': 'ريال مدريد', '2024-25': 'برشلونة'},
 'de.1': {'2010-11': 'بوروسيا دورتموند', '2011-12': 'بوروسيا دورتموند', **{f'{y}-{str(y+1)[2:]}': 'بايرن ميونخ' for y in range(2012, 2023)}, '2023-24': 'باير ليفركوزن', '2024-25': 'بايرن ميونخ'},
 'it.1': {**{f'{y}-{str(y+1)[2:]}': 'يوفنتوس' for y in range(2013, 2020)}, '2020-21': 'إنتر ميلان', '2021-22': 'ميلان', '2022-23': 'نابولي', '2023-24': 'إنتر ميلان'},
 'fr.1': {'2014-15': 'باريس سان جيرمان', '2015-16': 'باريس سان جيرمان', '2016-17': 'موناكو', '2017-18': 'باريس سان جيرمان', '2018-19': 'باريس سان جيرمان', '2020-21': 'ليل', '2021-22': 'باريس سان جيرمان', '2022-23': 'باريس سان جيرمان', '2023-24': 'باريس سان جيرمان', '2024-25': 'باريس سان جيرمان'},
}
DEDUCT = {('en.1', '2023-24'), ('it.1', '2022-23')}  # seasons with points deductions: no points/position questions
LRM = '\u200e'
out = defaultdict(dict)

def add(cat, p, q, a):
    out[cat].setdefault(q, [p, q, str(a)])

def ft(m):
    s = m.get('score')
    if isinstance(s, dict): return s.get('ft')
    return None

def season_label(s): return s.replace('-', '/')  # 2014-15 -> 2014/15
def goals_word(n):
    r = n % 100
    return 'هدف واحد' if n == 1 else 'هدفان' if n == 2 else f'{n} أهداف' if 3 <= r <= 10 else f'{n} هدفاً'

def score_answer(h, a, gh, ga):
    if gh == ga: return f'تعادل الفريقان {LRM}{gh}-{ga}'
    w, l = (h, a) if gh > ga else (a, h)
    return f'فاز {w} بنتيجة {LRM}{max(gh, ga)}-{min(gh, ga)}'

# ---- second source: engsoccerdata (jalapic) ----
import csv, datetime
from collections import Counter
ESD = {'en.1': ('england', lambda r: r['tier'] == '1'), 'es.1': ('spain', lambda r: r['tier'] == '1' and r.get('round', 'league') == 'league'),
       'de.1': ('germany', lambda r: r['tier'] == '1'), 'it.1': ('italy', lambda r: r['tier'] == '1'), 'fr.1': ('france', lambda r: r['tier'] == '1')}
SECOND = {}
for lg, (fn, keep) in ESD.items():
    idx = defaultdict(list)
    for r in csv.DictReader(open(f'/home/claude/ext/engsoccerdata/data-raw/{fn}.csv', encoding='utf-8')):
        if r['Date'] < '2010-07-01' or not keep(r): continue
        idx[r['Date']].append((r['home'], r['visitor'], int(r['hgoal']), int(r['vgoal'])))
    SECOND[lg] = idx
def near(lg, date):
    d = datetime.date.fromisoformat(date)
    for k in (0, -1, 1, -2, 2, -3, 3):
        yield from SECOND[lg].get(str(d + datetime.timedelta(days=k)), [])
# learn name mapping from matches with same date and same score
MAPV = {}
for lg in LEAGUES:
    co = defaultdict(Counter)
    for f in glob.glob(f'{FJ}/*/{lg}.json'):
        for m in json.load(open(f))['matches']:
            sc = (m.get('score') or {}).get('ft') if isinstance(m.get('score'), dict) else None
            if not sc: continue
            for h, a, gh, ga in SECOND[lg].get(m['date'], []):
                if (gh, ga) == tuple(sc): co[m['team1']][h] += 1; co[m['team2']][a] += 1
    MAPV[lg] = {k: v.most_common(1)[0][0] for k, v in co.items() if v}
VER = {'ok': 0, 'bad': 0, 'none': 0}
def verified(lg, m):
    h2, a2 = MAPV[lg].get(m['team1']), MAPV[lg].get(m['team2'])
    if not h2 or not a2: VER['none'] += 1; return False
    for h, a, gh, ga in near(lg, m['date']):
        if h == h2 and a == a2:
            ok = [gh, ga] == list(ft(m)); VER['ok' if ok else 'bad'] += 1; return ok
    VER['none'] += 1; return False

missing = set()
for lg, (cat, full) in LEAGUES.items():
    for f in sorted(glob.glob(f'{FJ}/*/{lg}.json')):
        s = f.split('/')[-2]
        if '-' not in s or s >= '2026': continue
        ms = json.load(open(f))['matches']
        played = [m for m in ms if ft(m)]
        allv = [verified(lg, m) for m in played]
        complete = len(played) == len(ms) and all(allv) and not (lg == 'fr.1' and s == '2019-20')
        played_v = [m for m, v in zip(played, allv) if v]
        sl = season_label(s)
        # matches: only those confirmed by the second source
        for m in played_v:
            h, a = CLUBS.get(m['team1']), CLUBS.get(m['team2'])
            if not h or not a:
                missing.add(m['team1'] if not h else m['team2']); continue
            gh, ga = ft(m)
            big = h in BIG or a in BIG
            p = 400 if (h in BIG and a in BIG) else 600
            add(cat, p, f'ما نتيجة مباراة {h} و{a} على ملعب {h} في {full} موسم {sl}؟', score_answer(h, a, gh, ga))
        if not complete: continue
        T = defaultdict(lambda: dict(p=0, w=0, d=0, l=0, gf=0, ga=0))
        for m in played:
            h, a = CLUBS[m['team1']], CLUBS[m['team2']]; gh, ga = ft(m)
            for t, f1, f2 in ((h, gh, ga), (a, ga, gh)):
                x = T[t]; x['gf'] += f1; x['ga'] += f2
                if f1 > f2: x['w'] += 1; x['p'] += 3
                elif f1 == f2: x['d'] += 1; x['p'] += 1
                else: x['l'] += 1
        table = sorted(T.items(), key=lambda kv: (-kv[1]['p'], -(kv[1]['gf'] - kv[1]['ga']), -kv[1]['gf']))
        champ = table[0][0]
        known = KNOWN[lg].get(s)
        assert known == champ, (lg, s, champ, known)
        recent = int(s[:4]) >= 2015
        add(cat, 200, f'من بطل {full} موسم {sl}؟', champ)
        pts = [x['p'] for _, x in table]
        trust = (lg, s) not in DEDUCT and lg != 'fr.1'
        if trust and pts[1] != pts[0] and pts[1] != pts[2]:
            add(cat, 400, f'من وصيف {full} موسم {sl}؟', table[1][0])
        if trust and pts[-1] != pts[-2]:
            add(cat, 600, f'ما الفريق الذي احتل المركز الأخير في {full} موسم {sl}؟', table[-1][0])
        add(cat, 600, f'كم نقطة جمع {champ} عندما توّج بلقب {full} موسم {sl}؟', f'{table[0][1]["p"]} نقطة')
        gf = sorted(T.items(), key=lambda kv: -kv[1]['gf'])
        if gf[0][1]['gf'] != gf[1][1]['gf']:
            add(cat, 600, f'ما الفريق الأكثر تسجيلاً للأهداف في {full} موسم {sl}؟', f'{gf[0][0]} ({goals_word(gf[0][1]["gf"])})')
        ga_ = sorted(T.items(), key=lambda kv: kv[1]['ga'])
        if ga_[0][1]['ga'] != ga_[1][1]['ga']:
            add(cat, 600, f'ما الفريق الأقل استقبالاً للأهداف في {full} موسم {sl}؟', f'{ga_[0][0]} ({goals_word(ga_[0][1]["ga"])})')
        for i, (t, x) in enumerate(table):
            p = 400 if t in BIG else 600
            add(cat, p, f'كم هدفاً سجّل {t} في {full} موسم {sl}؟', goals_word(x['gf']))
            add(cat, p, f'كم مباراة فاز بها {t} في {full} موسم {sl}؟', f'{x["w"]}')
            if trust and pts.count(x['p']) == 1:
                add(cat, p, f'في أي مركز أنهى {t} {full} موسم {sl}؟', f'المركز {i + 1}')
                add(cat, p, f'كم نقطة جمع {t} في {full} موسم {sl}؟', f'{x["p"]} نقطة')

# ---- World Cup (1930-2022; the 2026 file disagrees with published results, so it is left out) ----
WC = 'كأس العالم'
WCN = {'Algeria': 'الجزائر', 'Angola': 'أنغولا', 'Argentina': 'الأرجنتين', 'Australia': 'أستراليا', 'Austria': 'النمسا', 'Belgium': 'بلجيكا', 'Bolivia': 'بوليفيا',
       'Bosnia & Herzegovina': 'البوسنة والهرسك', 'Bosnia-Herzegovina': 'البوسنة والهرسك', 'Brazil': 'البرازيل', 'Bulgaria': 'بلغاريا', 'Cameroon': 'الكاميرون', 'Canada': 'كندا',
       'Chile': 'تشيلي', 'China': 'الصين', 'Colombia': 'كولومبيا', 'Costa Rica': 'كوستاريكا', 'Croatia': 'كرواتيا', 'Cuba': 'كوبا', 'Czech Republic': 'التشيك',
       'Czechoslovakia': 'تشيكوسلوفاكيا', "Côte d'Ivoire": 'ساحل العاج', 'Ivory Coast': 'ساحل العاج', 'Denmark': 'الدنمارك', 'Dutch East Indies': 'جزر الهند الشرقية الهولندية',
       'East Germany': 'ألمانيا الشرقية', 'Ecuador': 'الإكوادور', 'Egypt': 'مصر', 'El Salvador': 'السلفادور', 'England': 'إنجلترا', 'France': 'فرنسا', 'Germany': 'ألمانيا',
       'Ghana': 'غانا', 'Greece': 'اليونان', 'Haiti': 'هايتي', 'Honduras': 'هندوراس', 'Hungary': 'المجر', 'Iceland': 'آيسلندا', 'Iran': 'إيران', 'Iraq': 'العراق',
       'Ireland': 'أيرلندا', 'Italy': 'إيطاليا', 'Jamaica': 'جامايكا', 'Japan': 'اليابان', 'Kuwait': 'الكويت', 'Mexico': 'المكسيك', 'Morocco': 'المغرب',
       'Netherlands': 'هولندا', 'New Zealand': 'نيوزيلندا', 'Nigeria': 'نيجيريا', 'North Korea': 'كوريا الشمالية', 'Northern Ireland': 'أيرلندا الشمالية', 'Norway': 'النرويج',
       'Panama': 'بنما', 'Paraguay': 'باراغواي', 'Peru': 'بيرو', 'Poland': 'بولندا', 'Portugal': 'البرتغال', 'Qatar': 'قطر', 'Romania': 'رومانيا', 'Russia': 'روسيا',
       'Saudi Arabia': 'السعودية', 'Scotland': 'اسكتلندا', 'Senegal': 'السنغال', 'Serbia': 'صربيا', 'Serbia and Montenegro': 'صربيا والجبل الأسود', 'Slovakia': 'سلوفاكيا',
       'Slovenia': 'سلوفينيا', 'South Africa': 'جنوب أفريقيا', 'South Korea': 'كوريا الجنوبية', 'Soviet Union': 'الاتحاد السوفيتي', 'Spain': 'إسبانيا', 'Sweden': 'السويد',
       'Switzerland': 'سويسرا', 'Togo': 'توغو', 'Trinidad and Tobago': 'ترينيداد وتوباغو', 'Tunisia': 'تونس', 'Turkey': 'تركيا', 'USA': 'الولايات المتحدة',
       'United States': 'الولايات المتحدة', 'Ukraine': 'أوكرانيا', 'United Arab Emirates': 'الإمارات', 'Uruguay': 'الأوروغواي', 'Wales': 'ويلز', 'West Germany': 'ألمانيا الغربية',
       'Yugoslavia': 'يوغوسلافيا', 'Zaire': 'زائير'}
HOSTS = {1930: 'الأوروغواي', 1934: 'إيطاليا', 1938: 'فرنسا', 1950: 'البرازيل', 1954: 'سويسرا', 1958: 'السويد', 1962: 'تشيلي', 1966: 'إنجلترا', 1970: 'المكسيك', 1974: 'ألمانيا الغربية',
         1978: 'الأرجنتين', 1982: 'إسبانيا', 1986: 'المكسيك', 1990: 'إيطاليا', 1994: 'الولايات المتحدة', 1998: 'فرنسا', 2002: 'كوريا الجنوبية واليابان', 2006: 'ألمانيا',
         2010: 'جنوب أفريقيا', 2014: 'البرازيل', 2018: 'روسيا', 2022: 'قطر', 2026: 'الولايات المتحدة وكندا والمكسيك'}
WINNERS = {1930: 'الأوروغواي', 1934: 'إيطاليا', 1938: 'إيطاليا', 1950: 'الأوروغواي', 1954: 'ألمانيا الغربية', 1958: 'البرازيل', 1962: 'البرازيل', 1966: 'إنجلترا', 1970: 'البرازيل',
           1974: 'ألمانيا الغربية', 1978: 'الأرجنتين', 1982: 'إيطاليا', 1986: 'الأرجنتين', 1990: 'ألمانيا الغربية', 1994: 'البرازيل', 1998: 'فرنسا', 2002: 'البرازيل', 2006: 'إيطاليا',
           2010: 'إسبانيا', 2014: 'ألمانيا', 2018: 'فرنسا', 2022: 'الأرجنتين', 2026: 'إسبانيا'}
RUNNERS = {1930: 'الأرجنتين', 1934: 'تشيكوسلوفاكيا', 1938: 'المجر', 1950: 'البرازيل', 1954: 'المجر', 1958: 'السويد', 1962: 'تشيكوسلوفاكيا', 1966: 'ألمانيا الغربية', 1970: 'إيطاليا',
           1974: 'هولندا', 1978: 'هولندا', 1982: 'ألمانيا الغربية', 1986: 'ألمانيا الغربية', 1990: 'الأرجنتين', 1994: 'إيطاليا', 1998: 'البرازيل', 2002: 'ألمانيا', 2006: 'فرنسا',
           2010: 'هولندا', 2014: 'الأرجنتين', 2018: 'كرواتيا', 2022: 'فرنسا', 2026: 'الأرجنتين'}
# ---- second source: Fjelstul World Cup Database ----
FJD = '/home/claude/ext/worldcup/data-csv'
ALIAS = {'Korea': 'كوريا الجنوبية', 'Republic of Ireland': 'أيرلندا', 'Bosnia and Herzegovina': 'البوسنة والهرسك', 'Ivory Coast': 'ساحل العاج', 'United States': 'الولايات المتحدة'}
def ar(n): return WCN.get(n) or ALIAS.get(n)
FT = {int(r['year']): r for r in csv.DictReader(open(f'{FJD}/tournaments.csv', encoding='utf-8')) if "Men's" in r['tournament_name']}
RU = {int(r['tournament_name'][:4]): r['team_name'] for r in csv.DictReader(open(f'{FJD}/tournament_standings.csv', encoding='utf-8')) if "Men's" in r['tournament_name'] and r['position'] == '2'}
FM = defaultdict(list)
for r in csv.DictReader(open(f'{FJD}/matches.csv', encoding='utf-8')):
    if "Men's" in r['tournament_name']: FM[r['match_date']].append(r)
WCV = {'ok': 0, 'bad': 0, 'none': 0}
def wc_ok(date, a, b, g1, g2, pen):
    for r in FM.get(date, []):
        h, w = ar(r['home_team_name']), ar(r['away_team_name'])
        if {h, w} != {a, b}: continue
        s1, s2 = int(r['home_team_score']), int(r['away_team_score'])
        if h != a: s1, s2 = s2, s1
        p_ok = True
        if pen: p_ok = r['penalty_shootout'] == '1' and sorted(map(int, (r['home_team_score_penalties'], r['away_team_score_penalties']))) == sorted(pen)
        ok = (s1, s2) == (g1, g2) and p_ok
        WCV['ok' if ok else 'bad'] += 1; return ok
    WCV['none'] += 1; return False
def host_ok(y):
    if y == 2026: return True  # confirmed by web search (FIFA)
    h = FT[y]['host_country']; return all(x in HOSTS[y] for x in [ar(t.strip()) or t for t in re.split(r',| and ', h)])
for y in HOSTS:
    if y != 2026 and (ar(FT[y]['winner']) != WINNERS[y] or ar(RU[y]) != RUNNERS[y] or not host_ok(y)):
        print('WC mismatch', y, FT[y]['host_country'], FT[y]['winner'], RU[y]); continue
    p = 200 if y >= 1998 else 400 if y >= 1970 else 600
    add(WC, p, f'أين أقيمت بطولة كأس العالم {y}؟', HOSTS[y])
    add(WC, p, f'من فاز بكأس العالم {y}؟', WINNERS[y])
    add(WC, 600 if y < 1990 else 400, f'من وصيف كأس العالم {y}؟', RUNNERS[y] + (' (البطولة حُسمت بمجموعة نهائية لا بمباراة نهائية)' if y == 1950 else ''))
cnt = defaultdict(int)
for y, w in WINNERS.items(): cnt[w] += 1
for team, n in cnt.items():
    if team in ('ألمانيا الغربية', 'ألمانيا'): continue
    add(WC, 400, f'كم مرة فاز منتخب {team} بكأس العالم حتى 2026؟', {1: 'مرة واحدة', 2: 'مرتان'}.get(n, f'{n} مرات'))
add(WC, 400, 'كم مرة فاز منتخب ألمانيا بكأس العالم (مع ألقاب ألمانيا الغربية)؟', '4 مرات')
STAGE = {'Final': 'المباراة النهائية', 'Semi-final': 'نصف النهائي', 'Semi-finals': 'نصف النهائي', 'Semifinals': 'نصف النهائي', 'Quarter-final': 'ربع النهائي',
         'Quarter-finals': 'ربع النهائي', 'Quarterfinals': 'ربع النهائي', 'Round of 16': 'دور الـ16', 'Match for third place': 'مباراة المركز الثالث',
         'Third place match': 'مباراة المركز الثالث', 'Third place play-off': 'مباراة المركز الثالث', 'Third-place match': 'مباراة المركز الثالث', 'Third-place play-off': 'مباراة المركز الثالث'}
for f in sorted(glob.glob(f'{WJ}/*/worldcup.json')):
    y = int(f.split('/')[-2])
    if y > 2022: continue
    for m in json.load(open(f))['matches']:
        a, b = WCN.get(m['team1']), WCN.get(m['team2'])
        if not a or not b: continue
        s, r = m.get('score'), m['round']
        group = r.startswith('Matchday') or m.get('group')
        if isinstance(s, list) and group:
            g1, g2, note = s[0], s[1], ''
        elif isinstance(s, dict) and s.get('ft'):
            g1, g2 = s['et'] if s.get('et') else s['ft']
            note = ''
            if s.get('p'): note = f' ثم بركلات الترجيح {LRM}{max(s["p"])}-{min(s["p"])} لصالح {a if s["p"][0] > s["p"][1] else b}'
            elif s.get('et'): note = ' بعد التمديد'
        else:
            continue
        stage = 'دور المجموعات' if group else STAGE.get(r)
        if not stage: continue
        if not wc_ok(m['date'], a, b, g1, g2, s.get('p') if isinstance(s, dict) else None): continue
        big = stage in ('المباراة النهائية', 'نصف النهائي')
        p = (200 if y >= 2010 else 400) if stage == 'المباراة النهائية' else 400 if big or y >= 2014 else 600
        if g1 == g2 and note.startswith(' ثم'):
            ans = f'تعادلا {LRM}{g1}-{g2}{note}'
        elif g1 == g2:
            ans = f'تعادل المنتخبان {LRM}{g1}-{g2}'
        else:
            w, l = (a, b) if g1 > g2 else (b, a)
            ans = f'فاز منتخب {w} بنتيجة {LRM}{max(g1, g2)}-{min(g1, g2)}{note}'
        add(WC, p, f'ما نتيجة مباراة {a} و{b} في {stage} من كأس العالم {y}؟', ans)

print('missing clubs:', missing, 'match check:', VER, 'WC check:', WCV)
res = {k: list(v.values()) for k, v in out.items()}
for k, v in res.items(): print(k, len(v), [sum(1 for q in v if q[0] == p) for p in (200, 400, 600)])
json.dump(res, open('/home/claude/data/football.json', 'w'), ensure_ascii=False)
