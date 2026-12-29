import subprocess, time, os, ctypes, ctypes.wintypes as wt
from PIL import Image
exe=os.path.join(os.path.dirname(__file__),'Nobu14EditorPKTC.exe')
scen=os.path.join(os.path.dirname(__file__),'sceda19.orig.n14')
p=subprocess.Popen([exe], cwd=os.path.dirname(exe)); time.sleep(2.2)
u=ctypes.WinDLL('user32',use_last_error=True); g=ctypes.WinDLL('gdi32',use_last_error=True); k=ctypes.WinDLL('kernel32',use_last_error=True)
Proc=ctypes.WINFUNCTYPE(ctypes.c_bool, wt.HWND, wt.LPARAM)
def wins():
    out=[]
    def cb(h,l):
        x=wt.DWORD(); u.GetWindowThreadProcessId(h,ctypes.byref(x))
        if x.value==p.pid:
            b=ctypes.create_unicode_buffer(512); u.GetWindowTextW(h,b,512); c=ctypes.create_unicode_buffer(256); u.GetClassNameW(h,c,256)
            out.append((h,b.value,c.value,bool(u.IsWindowVisible(h))))
        return True
    u.EnumWindows(Proc(cb),0); return out
def child(h,cid=None,cls=None):
    out=[]
    def cb(ch,l):
        c=ctypes.create_unicode_buffer(256); u.GetClassNameW(ch,c,256); b=ctypes.create_unicode_buffer(512); u.GetWindowTextW(ch,b,512)
        out.append((ch,cid is None or u.GetDlgCtrlID(ch)==cid,c.value,b.value))
        return True
    u.EnumChildWindows(h,Proc(cb),0)
    return out
def capture(hwnd,name):
    r=wt.RECT(); u.GetWindowRect(hwnd,ctypes.byref(r)); w=r.right-r.left; h=r.bottom-r.top
    hdc=u.GetWindowDC(hwnd); mdc=g.CreateCompatibleDC(hdc); bmp=g.CreateCompatibleBitmap(hdc,w,h); g.SelectObject(mdc,bmp)
    u.PrintWindow(hwnd,mdc,2)
    class BMI(ctypes.Structure):
        _fields_=[('biSize',wt.DWORD),('biWidth',wt.LONG),('biHeight',wt.LONG),('biPlanes',wt.WORD),('biBitCount',wt.WORD),('biCompression',wt.DWORD),('biSizeImage',wt.DWORD),('biXPelsPerMeter',wt.LONG),('biYPelsPerMeter',wt.LONG),('biClrUsed',wt.DWORD),('biClrImportant',wt.DWORD)]
    bmi=BMI(); bmi.biSize=ctypes.sizeof(BMI); bmi.biWidth=w; bmi.biHeight=-h; bmi.biPlanes=1; bmi.biBitCount=32
    buf=ctypes.create_string_buffer(w*h*4); g.GetDIBits(mdc,bmp,0,h,buf,ctypes.byref(bmi),0)
    Image.frombuffer('RGB',(w,h),buf,'raw','BGRX',0,1).save(os.path.join(os.path.dirname(__file__),name))
    g.DeleteObject(bmp); g.DeleteDC(mdc); u.ReleaseDC(hwnd,hdc)
def get_clipboard():
    u.OpenClipboard(None)
    h=u.GetClipboardData(13)
    ptr=k.GlobalLock(h)
    txt=ctypes.wstring_at(ptr)
    k.GlobalUnlock(h); u.CloseClipboard(); return txt
main=[w for w in wins() if w[1].startswith('Nobu14Editor')][0][0]
u.PostMessageW(main,0x111,32774,0)
for _ in range(20):
    time.sleep(0.2)
    dlg=[w for w in wins() if w[2]=='#32770' and w[3]]
    if dlg: break
print('dlg',dlg)
dh=dlg[0][0]
edits=[x for x in child(dh) if x[2]=='Edit' and x[1]]
print('edits',edits)
edit=edits[0][0]
u.SendMessageW(edit,0x000C,0,ctypes.c_wchar_p(scen))
time.sleep(0.2)
u.PostMessageW(dh,0x111,1,0)
time.sleep(2.5)
print('after open wins',wins())
capture(main,'after_open.png')
# open historical officers
u.PostMessageW(main,0x111,32825,0); time.sleep(1.5)
capture(main,'officers.png')
# select all and copy
u.PostMessageW(main,0x111,32790,0); time.sleep(0.3)
u.PostMessageW(main,0x111,32778,0); time.sleep(0.7)
try:
    txt=get_clipboard()
    open(os.path.join(os.path.dirname(__file__),'officers_clip.txt'),'w',encoding='utf-8').write(txt)
    print('clipboard len',len(txt)); print(txt[:1500])
except Exception as e: print('clip err',repr(e))
p.terminate()
