import os, collections
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
def load(p):
    ls = open(p, encoding='utf-8').read().splitlines(); h = ls[0].split('\t')
    return h, [l.split('\t') for l in ls[1:] if l.strip()]
oh, out = load(os.path.join(ROOT, 'work', 'officers07_out.txt'))
ho = {n: j for j, n in enumerate(oh)}
names = ['织田信长','阿市','德姬','津田秀政','织田秀信','森可成','佐久间信荣','织田信秀','织田信清','织田信广','织田长益','织田信包','森长可','森兰丸','墙直政','墙安友','兼松正吉']
for nm in names:
    for r in out:
        if r[1] == nm:
            print('%-6s 序号%-5s 军团=%-10s 所在=%-8s 身分=%-4s 血族=%-4s 旗=%s 马印=%s 实父=%s' % (nm, r[0], r[ho['军团']] or '空', r[ho['所在']] or '空', r[ho['身分']], r[ho['血族']], r[ho['旗']], r[ho['马印']], r[ho['实父']] or '空'))
# check screenshot 1 idea: how many with various predicates for Oda
oda_force_officers = [r for r in out if r[ho['军团']] == '织田信长']
print('force Oda', len(oda_force_officers))
oda_bases = {'清洲城','那古野城','犬山城','末森城','鸣海城','沓掛城'}
at = [r for r in out if r[ho['所在']] in oda_bases]
print('at Oda bases', len(at), collections.Counter(r[ho['身分']] for r in at))
blood44 = [r for r in out if r[ho['血族']] == '44']
print('blood44', len(blood44), collections.Counter(r[ho['身分']] for r in blood44))
# union of force Oda, at bases, blood44
union = [r for r in out if r[ho['军团']] == '织田信长' or r[ho['所在']] in oda_bases or r[ho['血族']] == '44']
print('union force/bases/blood44', len(union), collections.Counter(r[ho['身分']] for r in union))
print('union non-dash', sum(1 for r in union if r[ho['身分']] != '-'))
# What sets give 57?
print('general at bases + ronin at bases + princess in force + dash at bases =', 16+18+2+4)
print('force + ronin at bases + dash at bases =', 18+18+4)
print('force + at bases (all) - overlap?', len(set(r[0] for r in oda_force_officers) | set(r[0] for r in at)))
print('force ∪ at bases size', len(set(r[0] for r in oda_force_officers) | set(r[0] for r in at)))
print('force ∪ at bases ∪ blood44', len(set(r[0] for r in oda_force_officers) | set(r[0] for r in at) | set(r[0] for r in blood44)))
# names in screenshot3 — what do they have in common? check blood/flag/history in original
_, orig = load(os.path.join(ROOT, 'work', 'officers07_recheck.txt'))
print('--- original rows for screenshot names ---')
for nm in ['森可成','佐久间信荣','津田秀政','织田秀信','织田信雄','织田信孝','织田信忠']:
    for r in orig:
        if r[1] == nm:
            print(nm, 'orig clan', r[ho['军团']], 'loc', r[ho['所在']], 'blood', r[ho['血族']], 'flag', r[ho['旗']], 'horse', r[ho['马印']], 'father', r[ho['实父']])
