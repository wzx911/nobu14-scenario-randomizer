import os,hashlib
d=r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis'
orig=open(os.path.join(d,'sceda19.orig.n14'),'rb').read()
out=open(os.path.join(d,'official_lwc_from_raw.bin'),'rb').read()
a=orig[0x4CE:]
print('orig lwc',len(a),'new',len(out),'equal',a==out)
print('md5 orig',hashlib.md5(a).hexdigest(),'new',hashlib.md5(out).hexdigest())
if a!=out:
    diffs=[i for i,(x,y) in enumerate(zip(a,out)) if x!=y]
    print('diff count',len(diffs),'first',diffs[:10])
