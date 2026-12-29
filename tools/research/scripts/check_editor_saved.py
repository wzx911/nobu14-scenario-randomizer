import os,sys,hashlib,struct
d=r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis'
sys.path.insert(0,d)
from lwc import lwc_decode
for fn in ['sceda19_orig_placeholder','sceda19_random_test.n14','sceda19_editor_resaved.n14']:
    pass
for fn in ['sceda19_random_test.n14','sceda19_editor_resaved.n14']:
    b=open(os.path.join(d,fn),'rb').read()
    print('===',fn,len(b),hashlib.md5(b).hexdigest())
    print('head',b[:32].hex(' '))
    idx=b.find(bytes.fromhex('4c57431a'))
    print('LWC magic at',hex(idx) if idx>=0 else None)
    if idx>=0:
        lwc=b[idx:]
        magic,orig,pay=struct.unpack_from('<III',lwc,0)
        print('lwc orig',orig,'pay',pay,'total',len(lwc),'idx+0x10c+pay',idx+0x10c+pay,'filelen',len(b))
        raw=lwc_decode(lwc)
        print('raw len',len(raw),'md5',hashlib.md5(raw).hexdigest())
        open(os.path.join(d,'raw_'+fn.split('.')[0]+'.bin'),'wb').write(raw)
# compare decoded raw of random_test and editor_resaved
r1=open(os.path.join(d,'raw_sceda19_random_test.bin'),'rb').read()
r2=open(os.path.join(d,'raw_sceda19_editor_resaved.bin'),'rb').read()
print('raw files equal?',r1==r2,'lens',len(r1),len(r2))
if r1!=r2:
    diffs=[i for i,(a,b) in enumerate(zip(r1,r2)) if a!=b]
    print('diff count',len(diffs),'first',[(hex(i),r1[i],r2[i]) for i in diffs[:20]])
