import os, collections
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
def load(p):
    ls = open(p, encoding='utf-8').read().splitlines(); h = ls[0].split('\t')
    return h, [l.split('\t') for l in ls[1:] if l.strip()]
h, rows = load(os.path.join(ROOT, 'work', 'officers07_out.txt'))
i = {n: j for j, n in enumerate(h)}
def S(pred): return {r[0] for r in rows if pred(r)}
oda_bases = {'清洲城','那古野城','犬山城','末森城','鸣海城','沓掛城'}
sets = {
 'force': S(lambda r: r[i['军团']] == '织田信长'),
 'base': S(lambda r: r[i['所在']] in oda_bases),
 'blood44': S(lambda r: r[i['血族']] == '44'),
 'flag1': S(lambda r: r[i['旗']] == '1'),
 'ronin@base': S(lambda r: r[i['所在']] in oda_bases and r[i['身分']] == '浪人'),
 'general@base': S(lambda r: r[i['所在']] in oda_bases and r[i['身分']] == '一般'),
 'princess_force': S(lambda r: r[i['军团']] == '织田信长' and r[i['身分']] == '公主'),
 'dash@base': S(lambda r: r[i['所在']] in oda_bases and r[i['身分']] == '-'),
}
for k, v in sets.items(): print(k, len(v))
# all pairwise unions / sums
import itertools
keys = list(sets)
for n in (1,2,3):
    for combo in itertools.combinations(keys, n):
        u = set().union(*[sets[c] for c in combo])
        if len(u) == 57:
            print('UNION == 57:', combo, {c: len(sets[c]) for c in combo})
        if sum(len(sets[c]) for c in combo) == 57:
            print('SUM == 57:', combo)
# other possible sets
print('force + base =', len(sets['force'] | sets['base']))
print('force + base + blood44 =', len(sets['force'] | sets['base'] | sets['blood44']))
print('force + base + blood44 + flag1 =', len(sets['force'] | sets['base'] | sets['blood44'] | sets['flag1']))
# Count all officers "associated": at Oda bases with status 一般 or 浪人 + princess force
print('gen@base + ronin@base + princess_force =', len(sets['general@base'] | sets['ronin@base'] | sets['princess_force']))
# what about 没年>=1615 filter
def age_ok(r):
    try: return int(r[i['没年']]) >= 1615
    except: return False
print('force with alive', sum(1 for r in rows if r[i['军团']]=='织田信长' and age_ok(r)))
print('base with alive', sum(1 for r in rows if r[i['所在']] in oda_bases and age_ok(r)))
print('base general with alive', sum(1 for r in rows if r[i['所在']] in oda_bases and r[i['身分']]=='一般' and age_ok(r)))
# Birth<=1615
print('force birth<=1615', sum(1 for r in rows if r[i['军团']]=='织田信长' and r[i['生年']] and int(r[i['生年']])<=1615))
# combine force(18)+base ronin(18)+base dash(4)+princess(2)+force? counted. 
# Try: base(38) + force(18) - overlap: overlap = force & base = 16(gen) → 40.
# 57 could be: base(38) + force&notbase(2 princess) + blood44 not in those(?) 
extra_blood = sets['blood44'] - sets['force'] - sets['base']
print('blood44 outside force/base', len(extra_blood))
print('base+force+blood', len(sets['base'] | sets['force'] | sets['blood44']))
