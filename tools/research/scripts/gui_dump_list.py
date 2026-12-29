import subprocess, time, os, ctypes, ctypes.wintypes as wt, sys
from PIL import Image
menu=int(sys.argv[1]); outname=sys.argv[2]
exe=os.path.join(os.path.dirname(__file__),'Nobu14EditorPKTC.exe')
scen=os.path.join(os.path.dirname(__file__),'sceda19.orig.n14')
p=subprocess.Popen([exe,scen], cwd=os.path.dirname(exe)); time.sleep(2.5)
u=ctypes.WinDLL('user32',use_last_error=True); g=ctypes.WinDLL('gdi32',use_last_error=True)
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
cands=[w for w in wins() if w[1].startswith('Nobu14Editor') and w[3]]
def area(w):
    r=wt.RECT(); u.GetWindowRect(w[0],ctypes.byref(r)); return (r.right-r.left)*(r.bottom-r.top)
main=max(cands,key=area)[0]
u.PostMessageW(main,0x111,menu,0); time.sleep(1.5)
u.PostMessageW(main,0x111,32790,0); time.sleep(0.4)
u.PostMessageW(main,0x111,32778,0); time.sleep(1.0)
# screenshot
r=wt.RECT(); u.GetWindowRect(main,ctypes.byref(r)); w=r.right-r.left; h=r.bottom-r.top
hdc=u.GetWindowDC(main); mdc=g.CreateCompatibleDC(hdc); bmp=g.CreateCompatibleBitmap(hdc,w,h); g.SelectObject(mdc,bmp); u.PrintWindow(main,mdc,2)
class BMI(ctypes.Structure):
    _fields_=[('biSize',wt.DWORD),('biWidth',wt.LONG),('biHeight',wt.LONG),('biPlanes',wt.WORD),('biBitCount',wt.WORD),('biCompression',wt.DWORD),('biSizeImage',wt.DWORD),('biXPelsPerMeter',wt.LONG),('biYPelsPerMeter',wt.LONG),('biClrUsed',wt.DWORD),('biClrImportant',wt.DWORD)]
bmi=BMI(); bmi.biSize=ctypes.sizeof(BMI); bmi.biWidth=w; bmi.biHeight=-h; bmi.biPlanes=1; bmi.biBitCount=32
buf=ctypes.create_string_buffer(w*h*4); g.GetDIBits(mdc,bmp,0,h,buf,ctypes.byref(bmi),0)
Image.frombuffer('RGB',(w,h),buf,'raw','BGRX',0,1).save(os.path.join(os.path.dirname(__file__),outname))
p.terminate(); print('done')

