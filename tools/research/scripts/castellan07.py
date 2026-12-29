import collections
lines = open(r'nobu14_analysis\sceda07\officers07.txt', encoding='utf-8').read().splitlines()
hdr = lines[0].split('\t'); rows = [l.split('\t') for l in lines[1:] if l.strip()]
byseq = {int(r[0]): r for r in rows}
for nm in ('织田信友', '藤田康邦', '铃木重则', '北条纲成', '筒井顺庆'):
    m = [r for r in rows if r[1] == nm]
    for r in m:
        print(nm, 'seq', r[0], 'clan', r[4], 'loc', r[5], 'status', r[6], 'birth', r[25], 'appear', r[26], 'death', r[27], 'rank', r[38])
# Castellan list from bases07
bl = open(r'work\bases07.txt', encoding='utf-8').read().splitlines()
bh = bl[0].split('\t'); br = [l.split('\t') for l in bl[1:] if l.strip()]
# Map castellan names to officer seq; check all found, statuses, clans, locations
officer_by_name = {}
for r in rows:
    officer_by_name.setdefault(r[1], []).append(r)
cast = []
for r in br:
    nm = r[4]
    m = officer_by_name.get(nm)
    cast.append((int(r[0]), r[1], r[3], nm, len(m) if m else 0, m[0][0] if m else None, m[0][6] if m else None, m[0][5] if m else None, m[0][4] if m else None))
print('castellans found unique', sum(1 for c in cast if c[4] == 1), '/', len(cast))
print('castellan missing', [c for c in cast if c[4] != 1][:20])
print('castellan status', collections.Counter(c[6] for c in cast))
print('castellan loc==base', sum(1 for c in cast if c[7] == c[1]), '/', len(cast))
print('castellan clan==base clan', sum(1 for c in cast if c[8] == c[2]), '/', len(cast))
# is castellan = lord for 76 bases; others are different
print('castellan == clan (lord) count', sum(1 for c in cast if c[3] == c[2]))
