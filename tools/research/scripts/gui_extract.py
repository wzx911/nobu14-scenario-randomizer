import subprocess, time, os, ctypes, ctypes.wintypes as wt, sys
from PIL import Image
menu=int(sys.argv[1]) if len(sys.argv)>1 else 32825
outname=sys.argv[2] if len(sys.argv)>2 else 'list.png'
clipout=sys.argv[3] if len(sys.argv)>3 else 'list_clip.txt'
exe=os.path.join(os.path.dirname(__file__),'Nobu14EditorPKTC.exe')
scen=os.environ.get('SCEN_PATH', os.path.join(os.path.dirname(__file__),'sceda19.orig.n14'))
p=subprocess.Popen([exe], cwd=os.path.dirname(exe)); time.sleep(2.5)
u=ctypes.WinDLL('user32',use_last_error=True); g=ctypes.WinDLL('gdi32',use_last_error=True)
Proc=ctypes.WINFUNCTYPE(ctypes.c_bool, wt.HWND, wt.LPARAM)
def wins():
    out=[]
    def cb(h,l):
        x=wt.DWORD(); u.GetWindowThreadProcessId(h,ctypes.byref(x))
        if x.value==p.pid:
            b=ctypes.create_unicode_buffer(512); u.GetWindowTextW(h,b,512); c=ctypes.create_unicode_buffer(256); u.GetClassNameW(h,c,256)
            r=wt.RECT(); u.GetWindowRect(h,ctypes.byref(r))
            out.append((h,b.value,c.value,bool(u.IsWindowVisible(h)),r.right-r.left,r.bottom-r.top))
        return True
    u.EnumWindows(Proc(cb),0); return out
def children(h):
    out=[]
    def cb(ch,l):
        c=ctypes.create_unicode_buffer(256); u.GetClassNameW(ch,c,256); cid=u.GetDlgCtrlID(ch)
        out.append((ch,cid,c.value))
        return True
    u.EnumChildWindows(h,Proc(cb),0); return out
main=sorted([w for w in wins() if w[2].startswith('Afx') and w[3]], key=lambda w:-w[4]*w[5])[0][0]
print('main',hex(main))
u.PostMessageW(main,0x111,32774,0)
dlg=None
for _ in range(30):
    time.sleep(0.15)
    ds=[w for w in wins() if w[2]=='#32770' and w[3]]
    if ds: dlg=ds[0][0]; break
print('dlg',dlg)
edits=[c for c in children(dlg) if c[2]=='Edit' and c[1]==1148]
print('edits',edits)
u.SendMessageW(edits[0][0],0xC,0,ctypes.c_wchar_p(scen)); time.sleep(0.2)
u.PostMessageW(dlg,0x111,1,0)
time.sleep(3)
print('wins after',[(hex(w[0]),w[1],w[4],w[5]) for w in wins() if w[2].startswith('Afx')])
u.PostMessageW(main,0x111,menu,0); time.sleep(1.5)
u.PostMessageW(main,0x111,32790,0); time.sleep(0.4)
u.PostMessageW(main,0x111,32778,0); time.sleep(1.0)
# clipboard
u.OpenClipboard(None); h=u.GetClipboardData(13); txt=''
if h:
    k=ctypes.WinDLL('kernel32',use_last_error=True); k.GlobalLock.restype=ctypes.c_void_p
    ptr=k.GlobalLock(ctypes.c_void_p(h))
    if ptr:
        txt=ctypes.wstring_at(ptr); k.GlobalUnlock(ctypes.c_void_p(h))
u.CloseClipboard()
open(os.path.join(os.path.dirname(__file__),clipout),'w',encoding='utf-8').write(txt)
print('clip',len(txt),repr(txt[:80]))
# screenshot
r=wt.RECT(); u.GetWindowRect(main,ctypes.byref(r)); w=r.right-r.left; hh=r.bottom-r.top
hdc=u.GetWindowDC(main); mdc=g.CreateCompatibleDC(hdc); bmp=g.CreateCompatibleBitmap(hdc,w,hh); g.SelectObject(mdc,bmp); u.PrintWindow(main,mdc,2)
class BMI(ctypes.Structure):
    _fields_=[('biSize',wt.DWORD),('biWidth',wt.LONG),('biHeight',wt.LONG),('biPlanes',wt.WORD),('biBitCount',wt.WORD),('biCompression',wt.DWORD),('biSizeImage',wt.DWORD),('biXPelsPerMeter',wt.LONG),('biYPelsPerMeter',wt.LONG),('biClrUsed',wt.DWORD),('biClrImportant',wt.DWORD)]
bmi=BMI(); bmi.biSize=ctypes.sizeof(BMI); bmi.biWidth=w; bmi.biHeight=-hh; bmi.biPlanes=1; bmi.biBitCount=32
buf=ctypes.create_string_buffer(w*hh*4); g.GetDIBits(mdc,bmp,0,hh,buf,ctypes.byref(bmi),0)
Image.frombuffer('RGB',(w,hh),buf,'raw','BGRX',0,1).save(os.path.join(os.path.dirname(__file__),outname))
p.terminate()
