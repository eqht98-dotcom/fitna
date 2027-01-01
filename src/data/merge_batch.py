import json, sys, re
h = json.load(open('hand.json'))
by = {c['n']: c for c in h}
norm = lambda s: re.sub(r'[\s؟?،,.«»"]', '', s)
for f in sys.argv[1:]:
    cur = None; added = {}
    for line in open(f, encoding='utf8'):
        line = line.strip()
        if not line: continue
        if line.startswith('#'):
            cur = line[1:].strip(); assert cur in by, cur; continue
        p, q, a = [x.strip() for x in line.split('|')]
        assert p in ('200', '400', '600') and q and a, line
        seen = {norm(x[1]) for x in by[cur]['q']}
        if norm(q) in seen: continue
        by[cur]['q'].append([int(p), q, a]); added[cur] = added.get(cur, 0) + 1
    print(f, added)
json.dump(h, open('hand.json', 'w'), ensure_ascii=False, indent=0)
for c in h: print(c['n'], len(c['q']))
