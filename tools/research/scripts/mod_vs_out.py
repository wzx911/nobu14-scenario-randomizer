import os, collections, struct, importlib.util
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'

def load(p):
    ls = open(p, encoding='utf-8').read().splitlines(); h = ls[0].split('\t')
    return h, [l.split('\t') for l in ls[1:] if l.strip()]

# mod scenario officer export
h, mod = load(os.path.join(ROOT, 'work', 'officers07_mod.txt'))
hi = {n: j for j, n in enumerate(h)}
for nm in ('津田秀政', '织田秀信', '森可成', '佐久间信荣', '织田信长', '森长可'):
    for r in mod:
        if r[1] == nm:
            print('MOD', nm, '军团', r[hi['军团']], '所在', r[hi['所在']], '身分', r[hi['身分']], '旗', r[hi['旗']], '血族', r[hi['血族']])
            break

# count Oda shown officers in mod scenario (一般+浪人 at Oda bases + princess with force)
bases_mod = None
# we don't have mod bases export; compute from officer rows: 一般 with 军团=织田信长 and 名称==军团 is daimyo; daimyo base loc
oda_names = [r for r in mod if r[hi['军团']] == '织田信长']
print('MOD Oda force all', len(oda_names), collections.Counter(r[hi['身分']] for r in oda_names))
oda_bases = {r[hi['所在']] for r in oda_names if r[hi['身分']] == '一般' and r[hi['名称']] == '织田信长'}
print('MOD Oda daimyo base(s)', oda_bases)

# compare with our output
h2, out = load(os.path.join(ROOT, 'work', 'officers07_out.txt'))
h2i = {n: j for j, n in enumerate(h2)}
oda_out = [r for r in out if r[h2i['军团']] == '织田信长']
print('OUT Oda force all', len(oda_out), collections.Counter(r[h2i['身分']] for r in oda_out))

# Count officers by 主な登場国 '尾張'
for tag, rows, ix in (('ORIG', load(os.path.join(ROOT, 'work', 'officers07_recheck.txt'))[1], load(os.path.join(ROOT, 'work', 'officers07_recheck.txt'))[0]),
                      ('OUT', out, h2)):
    i = {n: j for j, n in enumerate(ix)}
    c = collections.Counter(r[i['主な登場国']] for r in rows)
    print(tag, '主な登場国 top', c.most_common(5), '尾張 count', c.get('尾張'), '尾张国?', c.get('尾张国'))
    # officers whose 所属 (所在) is Oda bases
    oda_b = {'犬山城','鸣海城','那古野城','清洲城','末森城','沓掛城'}
    at = [r for r in rows if r[i['所在']] in oda_b]
    print(tag, 'at Oda bases', len(at), collections.Counter(r[i['身分']] for r in at))
    # those with 主な登場国 == '尾張' at Oda? etc
    nz = [r for r in rows if r[i['主な登場国']] == '尾張']
    print(tag, '尾張 officers by status', collections.Counter(r[i['身分']] for r in nz))
