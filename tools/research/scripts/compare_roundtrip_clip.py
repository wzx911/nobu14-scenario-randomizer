import os,hashlib
d=r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis'
a=open(os.path.join(d,'officers_clip.txt'),encoding='utf-8-sig').read()
b=open(os.path.join(d,'roundtrip_clip.txt'),encoding='utf-8-sig').read()
print('sizes',len(a),len(b),'equal',a==b,'md5',hashlib.md5(a.encode()).hexdigest(),hashlib.md5(b.encode()).hexdigest())
if a!=b:
    al=a.splitlines(); bl=b.splitlines()
    print(len(al),len(bl))
    for i,(x,y) in enumerate(zip(al,bl)):
        if x!=y: print('first diff line',i,repr(x[:200]),repr(y[:200])); break
