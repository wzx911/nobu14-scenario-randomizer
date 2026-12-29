import ctypes, ctypes.wintypes as wt, time, os
user32=ctypes.WinDLL('user32',use_last_error=True)
EnumWindows=user32.EnumWindows
EnumWindowsProc=ctypes.WINFUNCTYPE(ctypes.c_bool, wt.HWND, wt.LPARAM)
wins=[]
def cb(hwnd,lp):
    pid=wt.DWORD(); user32.GetWindowThreadProcessId(hwnd,ctypes.byref(pid))
    buf=ctypes.create_unicode_buffer(512); user32.GetWindowTextW(hwnd,buf,512)
    if 'Nobu' in buf.value or 'Nobu14Editor' in buf.value:
        wins.append((hwnd,pid.value,buf.value,bool(user32.IsWindowVisible(hwnd))))
    return True
EnumWindows(EnumWindowsProc(cb),0)
print(wins)
for hwnd,pid,title,vis in wins:
    user32.ShowWindow(hwnd,9)
    user32.SetForegroundWindow(hwnd)
    time.sleep(0.5)
from PIL import ImageGrab
im=ImageGrab.grab(); im.save(os.path.join(os.path.dirname(__file__),'gui_front.png'))
