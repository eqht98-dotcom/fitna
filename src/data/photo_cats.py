"""Photo categories from Wikimedia Commons (files checked by eye on a preview sheet; licences listed in photo_files.txt).
Exec'd inside build.py after landmarks.py. Also builds «زووم»: a zoomed-in part of any of these photos."""
import hashlib as _h, random as _r
exec(open('photo_lists.py', encoding='utf8').read())
_FILES = {}
for _l in open('photo_files.txt', encoding='utf8'):
    if _l.strip():
        _k, _f, _lic = _l.rstrip('\n').split('|'); _FILES[_k] = _f
ICON = {'خمّن الملعب': 'ball', 'خمّن الأكلة': 'cup', 'خمّن الحيوان': 'bird', 'خمّن المدينة': 'globe2', 'خمّن السيارة': 'compass'}
FIX = {'الكبسة': 'الكبسة (المكبوس)'}
QTEXT = {'خمّن الملعب': 'ما اسم هذا الملعب؟', 'خمّن الأكلة': 'ما اسم هذه الأكلة؟', 'خمّن الحيوان': 'ما اسم هذا الحيوان؟',
         'خمّن المدينة': 'ما هذه المدينة؟', 'خمّن السيارة': 'ما نوع هذه السيارة؟'}
_path = lambda f: (lambda d: f'{d[0]}/{d[:2]}/{f}')(_h.md5(f.encode()).hexdigest())
ZOOMPOOL = [(p_, a_, _path(f_), 'ما هذا المعلم؟') for p_, a_, f_ in LANDMARKS]
for cat, L in PHOTO_LISTS.items():
    cats[cat] = {'ic': ICON[cat], 'q': {}}
    for i, (p_, a_, t_) in enumerate(L):
        f_ = _FILES.get(f'{cat}#{i}')
        if not f_: continue
        a_ = FIX.get(a_, a_)
        add(cat, p_, f'[photo:{_path(f_)}] {QTEXT[cat]}', a_)
        ZOOMPOOL.append((p_, a_, _path(f_), QTEXT[cat]))
_R = _r.Random(77)
cats['زووم'] = {'ic': 'star', 'q': {}}
for p_, a_, pth, qt in ZOOMPOOL:
    ox, oy = _R.randint(25, 75), _R.randint(25, 70)
    add('زووم', p_, f'[pzoom:{pth}@{ox},{oy}] صورة مكبّرة، {qt}', a_)
