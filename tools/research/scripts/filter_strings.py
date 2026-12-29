import os
d=os.path.dirname(__file__)
lines=open(os.path.join(d,'strings_uni.txt'),encoding='utf-8').read().splitlines()
keys=['剧本','武將','武将','城堡','城郭','居城','歷史','历史','讀取','读取','保存','打開','打开','sceda','fixdata','N14','n14','劇本','Van','Editor','Build','势力','勢力','據點','据点','設施','设施','政策','戰法','战法']
for ln in lines:
    parts=ln.split('	',1)
    if len(parts)<2: continue
    o,s=parts
    if any(k in s for k in keys) and len(s)<120:
        print(o,s)
