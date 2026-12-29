import ctypes, ctypes.wintypes as wt, os, time
from PIL import Image
user32=ctypes.WinDLL('user32',use_last_error=True)
gdi32=ctypes.WinDLL('gdi32',use_last_error=True)
EnumWindows=user32.EnumWindows; EnumWindowsProc=ctypes.WINFUNCTYPE(ctypes.c_bool, wt.HWND, wt.LPARAM)
wins=[]
def cb(hwnd,lp):
    pid=wt.DWORD(); user32.GetWindowThreadProcessId(hwnd,ctypes.byref(pid))
    buf=ctypes.create_unicode_buffer(512); user32.GetWindowTextW(hwnd,buf,512)
    cls=ctypes.create_unicode_buffer(256); user32.GetClassNameW(hwnd,cls,256)
    if 'Nobu' in buf.value or 'Nobu14Editor' in buf.value:
        wins.append((hwnd,pid.value,buf.value,cls.value,bool(user32.IsWindowVisible(hwnd))))
    return True
EnumWindows(EnumWindowsProc(cb),0)
print(wins)
for hwnd,pid,title,cls,vis in wins:
    rect=wt.RECT(); user32.GetWindowRect(hwnd,ctypes.byref(rect)); w=rect.right-rect.left; h=rect.bottom-rect.top
    print('rect',w,h,rect.left,rect.top)
    hdc=user32.GetWindowDC(hwnd)
    mdc=gdi32.CreateCompatibleDC(hdc); bmp=gdi32.CreateCompatibleBitmap(hdc,w,h); gdi32.SelectObject(mdc,bmp)
    res=user32.PrintWindow(hwnd,mdc,2)
    print('printwindow',res)
    class BMI(ctypes.Structure):
        _fields_=[('biSize',wt.DWORD),('biWidth',wt.LONG),('biHeight',wt.LONG),('biPlanes',wt.WORD),('biBitCount',wt.WORD),('biCompression',wt.DWORD),('biSizeImage',wt.DWORD),('biXPelsPerMeter',wt.LONG),('biYPelsPerMeter',wt.LONG),('biClrUsed',wt.DWORD),('biClrImportant',wt.DWORD)]
    bmi=BMI(); bmi.biSize=ctypes.sizeof(BMI); bmi.biWidth=w; bmi.biHeight=-h; bmi.biPlanes=1; bmi.biBitCount=32; bmi.biCompression=0
    buf=ctypes.create_string_buffer(w*h*4)
    lines=gdi32.GetDIBits(mdc,bmp,0,h,buf,ctypes.byref(bmi),0)
    im=Image.frombuffer('RGB',(w,h),buf,'raw','BGRX',0,1); im.save(os.path.join(os.path.dirname(__file__),f'win_{hwnd}.png'))
    gdi32.DeleteObject(bmp); gdi32.DeleteDC(mdc); user32.ReleaseDC(hwnd,hdc)
