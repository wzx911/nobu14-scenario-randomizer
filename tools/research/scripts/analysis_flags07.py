import os, struct, collections
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'

def load(p):
    ls = open(p, encoding='utf-8').read().splitlines()
    h = ls[0].split('\t')
    return h, [l.split('\t') for l in ls[1:] if l.strip()]

oh, out = load(os.path.join(ROOT, 'work', 'officers07_out.txt'))
_, orig = load(os.path.join(ROOT, 'work', 'officers07_recheck.txt'))
bh, bases = load(os.path.join(ROOT, 'work', 'bases07_out.txt'))
i = {n: j for j, n in enumerate(oh)}
bi = {n: j for j, n in enumerate(bh)}

oda_bases = {r[bi['名称']] for r in bases if r[bi['军团']] == '织田信长'}
print('oda bases', oda_bases)
for tag, rows in (('orig', orig), ('out', out)):
    oda_force = [r for r in rows if r[i['军团']] == '织田信长']
    oda_loc = [r for r in rows if r[i['所在']] in oda_bases]
    oda_blood = [r for r in rows if r[i['血族']] == '44']
    union = [r for r in rows if (r[i['军团']] == '织田信长' or r[i['所在']] in oda_bases or r[i['血族']] == '44')]
    print('==', tag, 'force', len(oda_force), 'loc', len(oda_loc), 'blood44', len(oda_blood), 'union', len(union),
          'non-(-) union', sum(1 for r in union if r[i['身分']] != '-'))
    print('   union status', collections.Counter(r[i['身分']] for r in union))
    print('   force status', collections.Counter(r[i['身分']] for r in oda_force))
    # counts: general at oda bases + ronin at oda bases + princess force + '-'
    print('   gen@loc', sum(1 for r in oda_loc if r[i['身分']] == '一般'),
          'ronin@loc', sum(1 for r in oda_loc if r[i['身分']] == '浪人'),
          'dash@loc', sum(1 for r in oda_loc if r[i['身分']] == '-'),
          'princess@force', sum(1 for r in oda_force if r[i['身分']] == '公主'))
    # 兵数, 石高, 人口 of Oda bases
    soma = lambda col: sum(int(r[bi[col]]) for r in bases if r[bi['军团']] == '织田信长')
    print('   Oda bases sum: 兵数', soma('兵数'), '石高', soma('石高'), '人口', soma('人口'), '商业', soma('商业'))
# flag analysis
print('\n--- 旗 field on original: by clan (top) ---')
clan_flag = collections.defaultdict(collections.Counter)
for r in orig:
    clan_flag[r[i['军团']]][r[i['旗']]] += 1
for c in ['织田信长', '上杉谦信', '武田信玄', '德川家康', '伊达政宗', '毛利元就', '岛津义久', '北条氏康']:
    print(c, clan_flag[c].most_common(5))
# daimyo flags
daimyo = [r for r in orig if r[i['身分']] == '一般' and r[i['名称']] == r[i['军团']] and r[i['军团']]]
print('daimyo 旗 dist', collections.Counter(r[i['旗']] for r in daimyo))
print('daimyo 马印 dist', collections.Counter(r[i['马印']] for r in daimyo))
print('daimyo sample', [(r[i['名称']], r[i['旗']], r[i['马印']], r[i['血族']]) for r in daimyo[:10]])
# non-zero flag officers
nz = [r for r in orig if r[i['旗']] != '0']
print('non-zero 旗 officers', len(nz))
for r in nz[:20]:
    print('  ', r[i['名称']], 'clan', r[i['军团']], 'flag', r[i['旗']], 'horse', r[i['马印']], 'status', r[i['身分']])
# moved officers with flag !=0 or horse !=0
moved = []
for a, b in zip(orig, out):
    if a[i['军团']] != b[i['军团']] or a[i['所在']] != b[i['所在']]:
        moved.append((a, b))
print('moved officers', len(moved))
mf = [(a[i['名称']], a[i['军团']], b[i['军团']], a[i['旗']], a[i['马印']], a[i['血族']]) for a, b in moved if a[i['旗']] != '0' or a[i['马印']] != '0']
print('moved with nonzero flag/horse', len(mf))
for x in mf[:20]: print('  ', x)
