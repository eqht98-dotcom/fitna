import json, shutil, os, re
s = open('template.html').read()
idx = json.load(open('/home/claude/data/bank2/index.json'))
L = '/home/claude/logo/v2/'
r = lambda f: open(L + f).read()
W = json.load(open('/home/claude/data/node_modules/world-countries/countries.json'))
c2 = {c['cca3']: c['cca2'].lower() for c in W}
txt = open('/home/claude/data/names.js', encoding='utf8').read()
FLM = {n: c2[k] for k, n in re.findall(r"([A-Z]{3}):\['([^']+)'", txt)}
FLM.update({'إنجلترا': 'gb-eng', 'اسكتلندا': 'gb-sct', 'ويلز': 'gb-wls', 'أيرلندا الشمالية': 'gb-nir', 'بريطانيا': 'gb', 'عُمان': 'om', 'الولايات المتحدة الأمريكية': 'us', 'الإمارات العربية المتحدة': 'ae',
            'جزر الهند الشرقية الهولندية': None, 'ألمانيا الشرقية': None, 'ألمانيا الغربية': 'de', 'الاتحاد السوفيتي': None, 'يوغوسلافيا': None, 'تشيكوسلوفاكيا': None, 'زائير': None, 'صربيا والجبل الأسود': None, 'عمّان': None})
out = s.replace('{{FLMAP}}', json.dumps(FLM, ensure_ascii=False)).replace('{{HEADER}}', r('inline-header.svg')).replace('{{LOCKUP}}', r('inline-lock-dark.svg')).replace('{{EMBLEM}}', r('inline-spark.svg')).replace('{{INDEX}}', json.dumps(idx, ensure_ascii=False))
shutil.rmtree('site', ignore_errors=True); os.makedirs('site/bank')
open('site/index.html', 'w').write(out)
for f in os.listdir('/home/claude/data/bank2'):
    if f.startswith('c'): shutil.copy('/home/claude/data/bank2/' + f, 'site/bank/' + f)
os.makedirs('site/flags', exist_ok=True)
for code in set(v for v in FLM.values() if v) | {'gb-eng', 'es', 'de', 'it', 'fr'}:
    shutil.copy(f'/home/claude/data/node_modules/flag-icons/flags/4x3/{code}.svg', f'site/flags/{code}.svg')
shutil.copytree('/home/claude/data/shapes', 'site/shapes')
open('/tmp/g.js', 'w').write(re.findall(r'<script>(.*?)</script>', out, re.S)[-1])
