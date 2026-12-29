import os,sys,hashlib
d=r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis'
sys.path.insert(0, d)
from lwc import lwc_encode, lwc_decode
orig=open(os.path.join(d,'sceda19.orig.n14'),'rb').read()
raw=open(os.path.join(d,'sceda19.raw.bin'),'rb').read()
assert lwc_decode(orig[0x4CE:])==raw
lwc=lwc_encode(raw)
test=orig[:0x4CE]+lwc
open(os.path.join(d,'sceda19_roundtrip_test.n14'),'wb').write(test)
print('lwc len',len(lwc),'test len',len(test),'orig LWC payload',len(orig)-0x5DA)
print('test header',test[0x4CE:0x4DE].hex(' '))
print('decode check',lwc_decode(test[0x4CE:])==raw)
print('md5',hashlib.md5(test).hexdigest())
