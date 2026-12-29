import collections, struct
lines = open(r'nobu14_analysis\sceda07\officers07.txt', encoding='utf-8').read().splitlines()
hdr = lines[0].split('\t')
rows = [l.split('\t') for l in lines[1:]]
idx = {n: i for i, n in enumerate(hdr)}
def show(pred, label, limit=8):
    r = [x for x in rows if pred(x)]
    print('---', label, len(r))
    for x in r[:limit]:
        print(x[idx['序号']], x[idx['名称']], '| 军团:', repr(x[idx['军团']]), '| 所在:', repr(x[idx['所在']]),
              '| 身分:', x[idx['身分']], '| 仕官年:', x[idx['仕官年']], '| 生年:', x[idx['生年']],
              '| 登场:', x[idx['登场年']], '| 没年:', x[idx['没年']], '| 格付:', x[idx['格付']])
for s in ['一般', '浪人', '公主', '-']:
    r = [x for x in rows if x[idx['身分']] == s]
    print(s, len(r), '军团空:', sum(1 for x in r if x[idx['军团']] == ''),
          '仕官年:', collections.Counter(x[idx['仕官年']] for x in r).most_common(5),
          '所在空:', sum(1 for x in r if x[idx['所在']] == ''))
show(lambda x: x[idx['身分']] == '浪人', '浪人')
show(lambda x: x[idx['身分']] == '-', '-')
show(lambda x: x[idx['身分']] == '公主', '公主')
# 大名本人是否都是 一般
forces = open(r'nobu14_analysis\sceda07\forces07.txt', encoding='utf-8').read().splitlines()
fh = forces[0].split('\t')
print('\nforces header', fh)
frows = [l.split('\t') for l in forces[1:] if l.strip()]
print('forces rows', len(frows))
names = {x[idx['名称']] for x in rows}
# 大名名字应该出现在 名称? 不一定，大名列显示的是姓名
for fr in frows[:80]:
    lord = fr[3]
    match = [x for x in rows if x[idx['名称']] == lord]
    if not match:
        # 姓+名 split fallback
        pass
print('lord match:', sum(1 for fr in frows if any(x[idx['名称']] == fr[3] for x in rows)), '/', len(frows))
for fr in frows[:10]:
    lord = fr[3]
    m = [x for x in rows if x[idx['名称']] == lord]
    print('force', fr[0], 'lord', repr(lord), '->', [(x[idx['序号']], x[idx['军团']], x[idx['所在']], x[idx['身分']]) for x in m])
# 身份一般但军团空
show(lambda x: x[idx['身分']] == '一般' and x[idx['军团']] == '', '一般但军团空')
# 同城计数（按所在）
print('一般同城 counts:', collections.Counter(x[idx['所在']] for x in rows if x[idx['身分']] == '一般').most_common(15))
print('不同所在城数(一般):', len({x[idx['所在']] for x in rows if x[idx['身分']] == '一般'}))
print('总不同所在:', len({x[idx['所在']] for x in rows}), '空所在:', sum(1 for x in rows if x[idx['所在']] == ''))
