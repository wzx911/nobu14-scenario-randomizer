import subprocess,time,os,ctypes,ctypes.wintypes as wt
exe=os.path.join(os.path.dirname(__file__),'Nobu14EditorPKTC.exe')
scen=os.path.join(os.path.dirname(__file__),'sceda19_random_test.n14')
outfile=os.path.join(os.path.dirname(__file__),'sceda19_editor_resaved.n14')
if os.path.exists(outfile): os.remove(outfile)
p=subprocess.Popen([exe],cwd=os.path.dirname(exe)); time.sleep(2.5)
u=ctypes.WinDLL('user32',use_last_error=True); Proc=ctypes.WINFUNCTYPE(ctypes.c_bool,wt.HWND,wt.LPARAM)
def wins():
    out=[]
    def cb(h,l):
        x=wt.DWORD(); u.GetWindowThreadProcessId(h,ctypes.byref(x))
        if x.value==p.pid:
            b=ctypes.create_unicode_buffer(512); u.GetWindowTextW(h,b,512); c=ctypes.create_unicode_buffer(256); u.GetClassNameW(h,c,256)
            r=wt.RECT(); u.GetWindowRect(h,ctypes.byref(r)); out.append((h,b.value,c.value,bool(u.IsWindowVisible(h)),r.right-r.left,r.bottom-r.top))
        return True
    u.EnumWindows(Proc(cb),0); return out
def children(h):
    out=[]
    def cb(ch,l):
        c=ctypes.create_unicode_buffer(256); u.GetClassNameW(ch,c,256); cid=u.GetDlgCtrlID(ch); b=ctypes.create_unicode_buffer(512); u.GetWindowTextW(ch,b,512)
        out.append((ch,cid,c.value,b.value)); return True
    u.EnumChildWindows(h,Proc(cb),0); return out
def waitwin():
    for _ in range(30):
        time.sleep(0.15); ds=[w for w in wins() if w[2]=='#32770' and w[3]]
        if ds: return ds[0][0]
    return None
def openfile(main,path):
    u.PostMessageW(main,0x111,32774,0); dlg=waitwin()
    ed=[c for c in children(dlg) if c[2]=='Edit' and c[1]==1148][0][0]
    u.SendMessageW(ed,0xC,0,ctypes.c_wchar_p(path)); time.sleep(0.15)
    u.PostMessageW(dlg,0x111,1,0); time.sleep(2.5)
main=sorted([w for w in wins() if w[2].startswith('Afx') and w[3]],key=lambda w:-w[4]*w[5])[0][0]
openfile(main,scen)
print('opened')
u.PostMessageW(main,0x111,32777,0); time.sleep(1)
sdlg=waitwin(); print('sdlg',sdlg)
ed=[c for c in children(sdlg) if c[2]=='Edit' and c[1]==1001][0][0]
u.SendMessageW(ed,0xC,0,ctypes.c_wchar_p(outfile)); time.sleep(0.2)
# print text after set
buf=ctypes.create_unicode_buffer(512); u.GetWindowTextW(ed,buf,512); print('edit now',repr(buf.value))
btn=[c for c in children(sdlg) if c[2]=='Button' and c[3].startswith('保存')][0][0]
print('button',btn)
u.PostMessageW(btn,0xF5,0,0)  # BM_CLICK
time.sleep(3)
for _ in range(5):
    ds=[w for w in wins() if w[2]=='#32770' and w[3]]
    if not ds: break
    print('extra dialog',ds[0][1],ds[0][2])
    # Try click button 是/确定/保存
    btns=[c for c in children(ds[0][0]) if c[2]=='Button']
    print('buttons',[(c[1],c[3]) for c in btns])
    target=[c for c in btns if c[3] in ('是(&Y)','是','确定','保存(&S)','替换')]
    if target: u.PostMessageW(target[0][0],0xF5,0,0)
    else: u.PostMessageW(ds[0][0],0x111,1,0)
    time.sleep(1)
print('exists',os.path.exists(outfile), os.path.getsize(outfile) if os.path.exists(outfile) else None)
# screenshot
from PIL import Image
g=ctypes.WinDLL('gdi32',use_last_error=True)
r=wt.RECT(); u.GetWindowRect(main,ctypes.byref(r)); w=r.right-r.left; hh=r.bottom-r.top
hdc=u.GetWindowDC(main); mdc=g.CreateCompatibleDC(hdc); bmp=g.CreateCompatibleBitmap(hdc,w,hh); g.SelectObject(mdc,bmp); u.PrintWindow(main,mdc,2)
class BMI(ctypes.Structure):
    _fields_=[('biSize',wt.DWORD),('biWidth',wt.LONG),('biHeight',wt.LONG),('biPlanes',wt.WORD),('biBitCount',wt.WORD),('biCompression',wt.DWORD),('biSizeImage',wt.DWORD),('biXPelsPerMeter',wt.LONG),('biYPelsPerMeter',wt.LONG),('biClrUsed',wt.DWORD),('biClrImportant',wt.DWORD)]
bmi=BMI(); bmi.biSize=ctypes.sizeof(BMI); bmi.biWidth=w; bmi.biHeight=-hh; bmi.biPlanes=1; bmi.biBitCount=32
buf=ctypes.create_string_buffer(w*hh*4); g.GetDIBits(mdc,bmp,0,hh,buf,ctypes.byref(bmi),0)
Image.frombuffer('RGB',(w,hh),buf,'raw','BGRX',0,1).save(os.path.join(os.path.dirname(__file__),'editor_resave.png'))
p.terminate()
