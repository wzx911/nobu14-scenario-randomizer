import collections, re, struct, json

ol = open(r'nobu14_analysis\sceda07\officers07.txt', encoding='utf-8').read().splitlines()
hdr = ol[0].split('\t'); rows = [l.split('\t') for l in ol[1:] if l.strip()]
byseq = {int(r[0]): r for r in rows}
# special names
for kw in ('虚構', '頭領', '頭', '众', '眾', '城代', '国人'):
    m = [r for r in rows if kw in r[1]]
    print(kw, len(m), [(r[0], r[1], r[4], r[5], r[6]) for r in m[:15]])
# officers with seq >= 1930 (extra blocks) grouped
print('seq>=1930 status', collections.Counter(r[6] for r in rows if int(r[0]) >= 1930))
print('seq>=1930 names sample', [(r[0], r[1], r[6], r[4], r[5]) for r in rows if int(r[0]) >= 1930][:60])
# 一般 with weird clan/loc
gen = [r for r in rows if r[6] == '一般']
print('一般 with seq>=1930', [(r[0], r[1]) for r in gen if int(r[0]) >= 1930][:30])
print('一般 namelike', [(r[0], r[1]) for r in gen if len(r[1]) <= 2][:20])
# counts per lord seat: use bases07 lord
bl = open(r'work\bases07.txt', encoding='utf-8').read().splitlines()
brows = [l.split('\t') for l in bl[1:] if l.strip()]
lords = {r[3]: r for r in brows}  # clan-> base row (base clan)
# actually each clan has several bases; lord seat is base whose 城主 == clan (大名)
seats = {}
for r in brows:
    if r[4] == r[3]:
        seats[r[3]] = r
print('seat bases', len(seats))
genperclan = collections.Counter(r[4] for r in gen)
seat_gen = {}
for clan, r in seats.items():
    seat_gen[clan] = sum(1 for x in gen if x[5] == r[1])
print('居城现有一般武将数（含大名）分布', collections.Counter(seat_gen.values()))
print('少于15的势力数', sum(1 for v in seat_gen.values() if v < 15), '多于15', sum(1 for v in seat_gen.values() if v > 15))
print('current gen per clan min/max', min(genperclan.values()), max(genperclan.values()))
print('clans with total <15', [(c, n) for c, n in genperclan.items() if n < 15])
# 一般 武将名字里带特殊占位
odd = [r for r in gen if ('虛' in r[1] or '虚' in r[1] or '頭' in r[1])]
print('odd gen', len(odd), [(r[0], r[1]) for r in odd[:30]])
# count deaths < 1615, births > 1615 among gen
print('一般 没年<1615', sum(1 for r in gen if r[27].strip().isdigit() and int(r[27]) < 1615))
print('一般 生年>1615', sum(1 for r in gen if r[25].strip().isdigit() and int(r[25]) > 1615))
print('一般 没年>1618 (for service year)', sum(1 for r in gen if r[27].strip().isdigit() and int(r[27]) > 1618))
