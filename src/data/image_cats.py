"""Image categories built from local open data (exec'd inside build.py after the flags block).
«شكل الدولة»: country silhouettes drawn from world-countries geo.json (ODbL, mledoze/countries).
«زووم العلم»: a zoomed window of a flag (flag-icons, MIT); the window with the most detail is chosen automatically."""
import math, io, json as _j
import cairosvg
from PIL import Image
os.makedirs('shapes', exist_ok=True)
GD = 'node_modules/world-countries/data/'
AREA = {c['cca3']: c.get('area', 0) for c in W}
SKIP = {'ESH', 'ISR', 'ATA'}

def rings(k):
    f = _j.load(open(GD + k.lower() + '.geo.json'))
    polys = []
    for ft in f['features']:
        g = ft['geometry']
        ps = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        polys += [p[0] for p in ps]
    lons = [x for r in polys for x, y in r]
    if max(lons) > 170 and min(lons) < -170:  # crosses the antimeridian
        polys = [[(x + 360 if x < 0 else x, y) for x, y in r] for r in polys]
    return polys

def parea(r):
    return abs(sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(r, r[1:] + r[:1]))) / 2

def shape_svg(k):
    polys = rings(k)
    big = max(polys, key=parea)
    bx = [x for x, y in big]; by = [y for x, y in big]
    cx, cy = (min(bx) + max(bx)) / 2, (min(by) + max(by)) / 2
    diag = math.hypot(max(bx) - min(bx), max(by) - min(by))
    keep = [r for r in polys if r is big or (parea(r) >= 0.004 * parea(big) and
            math.hypot(sum(x for x, y in r) / len(r) - cx, sum(y for x, y in r) / len(r) - cy) <= 1.2 * diag + 2)]
    lat0 = math.radians(cy); kx = math.cos(lat0)
    pts = [(x * kx, -y) for r in keep for x, y in r]
    x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts); y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
    s = 400 / max(x1 - x0, y1 - y0)
    W_, H_ = (x1 - x0) * s + 20, (y1 - y0) * s + 20
    d = ''
    for r in keep:
        q = [((x * kx - x0) * s + 10, (-y - y0) * s + 10) for x, y in r]
        d += 'M' + 'L'.join(f'{a:.1f},{b:.1f}' for a, b in q) + 'Z'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W_:.0f} {H_:.0f}">'
            f'<path d="{d}" fill="#f2a900" stroke="#10243a" stroke-width="2" stroke-linejoin="round"/></svg>')

SHP = 'شكل الدولة'
cats[SHP] = {'ic': 'globe2', 'q': {}}
for c in W:
    k = c['cca3']
    if k not in NAMES or k in SKIP or not os.path.exists(GD + k.lower() + '.geo.json'): continue
    fam, mid, a = k in FAMF, k in MIDF, AREA.get(k, 0)
    if fam and a >= 200000: p = 200
    elif fam or mid: p = 400
    elif a >= 150000: p = 600
    else: continue
    code = c['cca2'].lower()
    open(f'shapes/{code}.svg', 'w').write(shape_svg(k))
    add(SHP, p, f'[shape:{code}] لأي دولة هذا الشكل؟', NAMES[k])

ZM = 'زووم العلم'
cats[ZM] = {'ic': 'flag', 'q': {}}
ARABF = set('SAU ARE KWT QAT BHR OMN YEM IRQ JOR SYR LBN EGY SDN LBY TUN DZA MAR PSE'.split())
ZLOG = []; ZEDGE = 50
Z = 2.5  # zoom factor: the window shows 40% of the flag's width and height
for c in W:
    k = c['cca3']
    if k not in NAMES or GEO2.get(k, {}).get('iso2') != c['cca2'] or not (k in FAMF or k in MIDF): continue
    code = c['cca2'].lower()
    if code not in FLAGSET: continue
    png = cairosvg.svg2png(url=f'node_modules/flag-icons/flags/4x3/{code}.svg', output_width=200, output_height=150)
    im = Image.open(io.BytesIO(png)).convert('RGB').quantize(16).convert('RGB')
    ww, wh = int(200 / Z), int(150 / Z)
    best = None
    for L in range(0, 200 - ww + 1, 8):
        for T in range(0, 150 - wh + 1, 6):
            win = im.crop((L, T, L + ww, T + wh))
            cols = [n for n, _ in win.getcolors(256)]
            score = sum(1 for n in cols if n > ww * wh * 0.04)  # colours that really show
            g = win.resize((20, 15), Image.NEAREST).load()
            edge = sum(g[x, y] != g[x + 1, y] for x in range(19) for y in range(15)) + sum(g[x, y] != g[x, y + 1] for x in range(20) for y in range(14))
            sc = score * 10 + edge
            if best is None or sc > best[0]: best = (sc, L, T, score, edge)
    sc, L, T, ncol, edge = best
    ZLOG.append((NAMES[k], ncol, edge))
    if ncol < 3 and edge < ZEDGE: continue  # plain stripes of two colours fit too many flags
    ox = round(100 * (L / 200) / (1 - 1 / Z)); oy = round(100 * (T / 150) / (1 - 1 / Z))
    p = 200 if k in ARABF else 400 if k in FAMF else 600
    add(ZM, p, f'[zoom:{code}@{ox},{oy}] لأي دولة هذا الجزء المكبّر من العلم؟', NAMES[k])
