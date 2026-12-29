import subprocess, time, os, ctypes, ctypes.wintypes as wt
from PIL import Image
exe=os.path.join(os.path.dirname(__file__),'Nobu14EditorPKTC.exe')
scen=r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\sceda19.orig.n14'
p=subprocess.Popen([exe,scen], cwd=os.path.dirname(exe))
time.sleep(3)
print('poll',p.poll())
user32=ctypes.WinDLL('user32',use_last_error=True); gdi32=ctypes.WinDLL('gdi32',use_last_error=True)
Proc=ctypes.WINFUNCTYPE(ctypes.c_bool, wt.HWND, wt.LPARAM)
found=[]
def cb(hwnd,lp):
    pid=wt.DWORD(); user32.GetWindowThreadProcessId(hwnd,ctypes.byref(pid))
    if pid.value==p.pid:
        buf=ctypes.create_unicode_buffer(512); user32.GetWindowTextW(hwnd,buf,512)
        found.append((hwnd,buf.value,bool(user32.IsWindowVisible(hwnd))))
    return True
user32.EnumWindows(Proc(cb),0)
print(found)
# capture visible hwnd
from PIL import ImageGrab
for hwnd,title,vis in found:
    if vis and title:
        r=wt.RECT(); user32.GetWindowRect(hwnd,ctypes.byref(r)); w=r.right-r.left; h=r.bottom-r.top
        if w>500:
            hdc=user32.GetWindowDC(hwnd); mdc=gdi32.CreateCompatibleDC(hdc); bmp=gdi32.CreateCompatibleBitmap(hdc,w,h); gdi32.SelectObject(mdc,bmp); user32.PrintWindow(hwnd,mdc,2)
            class BMI(ctypes.Structure):
                _fields_=[('biSize',wt.DWORD),('biWidth',wt.LONG),('biHeight',wt.LONG),('biPlanes',wt.WORD),('biBitCount',wt.WORD),('biCompression',wt.DWORD),('biSizeImage',wt.DWORD),('biXPelsPerMeter',wt.LONG),('biYPelsPerMeter',wt.LONG),('biClrUsed',wt.DWORD),('biClrImportant',wt.DWORD)]
            bmi=BMI(); bmi.biSize=ctypes.sizeof(BMI); bmi.biWidth=w; bmi.biHeight=-h; bmi.biPlanes=1; bmi.biBitCount=32
            buf=ctypes.create_string_buffer(w*h*4); gdi32.GetDIBits(mdc,bmp,0,h,buf,ctypes.byref(bmi),0)
            Image.frombuffer('RGB',(w,h),buf,'raw','BGRX',0,1).save(os.path.join(os.path.dirname(__file__),'arg_open.png'))
p.terminate()
