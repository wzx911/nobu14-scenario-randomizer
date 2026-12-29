import subprocess, time, os, ctypes, ctypes.wintypes as wt
from PIL import Image
exe=os.path.join(os.path.dirname(__file__),'Nobu14EditorPKTC.exe')
p=subprocess.Popen([exe], cwd=os.path.dirname(exe))
print('pid',p.pid)
time.sleep(3)
print('poll',p.poll())
user32=ctypes.WinDLL('user32',use_last_error=True); gdi32=ctypes.WinDLL('gdi32',use_last_error=True)
EnumWindows=user32.EnumWindows; Proc=ctypes.WINFUNCTYPE(ctypes.c_bool, wt.HWND, wt.LPARAM)
wins=[]
def cb(hwnd,lp):
    pid=wt.DWORD(); user32.GetWindowThreadProcessId(hwnd,ctypes.byref(pid))
    if pid.value==p.pid:
        buf=ctypes.create_unicode_buffer(512); user32.GetWindowTextW(hwnd,buf,512)
        cls=ctypes.create_unicode_buffer(256); user32.GetClassNameW(hwnd,cls,256)
        r=wt.RECT(); user32.GetWindowRect(hwnd,ctypes.byref(r))
        wins.append((hwnd,buf.value,cls.value,bool(user32.IsWindowVisible(hwnd)),(r.left,r.top,r.right,r.bottom)))
    return True
user32.EnumWindows(Proc(cb),0)
print(wins)
for hwnd,title,cls,vis,rect in wins:
    if not vis: continue
    w=rect[2]-rect[0]; h=rect[3]-rect[1]
    if w<=0 or h<=0: continue
    hdc=user32.GetWindowDC(hwnd); mdc=gdi32.CreateCompatibleDC(hdc); bmp=gdi32.CreateCompatibleBitmap(hdc,w,h); gdi32.SelectObject(mdc,bmp)
    res=user32.PrintWindow(hwnd,mdc,2)
    class BMI(ctypes.Structure):
        _fields_=[('biSize',wt.DWORD),('biWidth',wt.LONG),('biHeight',wt.LONG),('biPlanes',wt.WORD),('biBitCount',wt.WORD),('biCompression',wt.DWORD),('biSizeImage',wt.DWORD),('biXPelsPerMeter',wt.LONG),('biYPelsPerMeter',wt.LONG),('biClrUsed',wt.DWORD),('biClrImportant',wt.DWORD)]
    bmi=BMI(); bmi.biSize=ctypes.sizeof(BMI); bmi.biWidth=w; bmi.biHeight=-h; bmi.biPlanes=1; bmi.biBitCount=32
    buf=ctypes.create_string_buffer(w*h*4)
    gdi32.GetDIBits(mdc,bmp,0,h,buf,ctypes.byref(bmi),0)
    im=Image.frombuffer('RGB',(w,h),buf,'raw','BGRX',0,1); fn=f'win_{hwnd}.png'; im.save(os.path.join(os.path.dirname(__file__),fn))
    print('saved',fn,w,h,'printwindow',res)
