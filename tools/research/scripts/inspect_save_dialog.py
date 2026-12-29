import subprocess, time, os, ctypes, ctypes.wintypes as wt
exe=os.path.join(os.path.dirname(__file__),'Nobu14EditorPKTC.exe')
scen=os.path.join(os.path.dirname(__file__),'sceda19_random_test.n14')
outfile=os.path.join(os.path.dirname(__file__),'sceda19_editor_resaved.n14')
if os.path.exists(outfile): os.remove(outfile)
p=subprocess.Popen([exe], cwd=os.path.dirname(exe)); time.sleep(2.5)
u=ctypes.WinDLL('user32',use_last_error=True)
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
        b=ctypes.create_unicode_buffer(512); u.GetWindowTextW(ch,b,512)
        r=wt.RECT(); u.GetWindowRect(ch,ctypes.byref(r))
        out.append((ch,cid,c.value,b.value,(r.right-r.left,r.bottom-r.top),bool(u.IsWindowVisible(ch))))
        return True
    u.EnumChildWindows(h,Proc(cb),0); return out
main=sorted([w for w in wins() if w[2].startswith('Afx') and w[3]],key=lambda w:-w[4]*w[5])[0][0]
u.PostMessageW(main,0x111,32774,0)
for _ in range(30):
    time.sleep(0.15); ds=[w for w in wins() if w[2]=='#32770' and w[3]]
    if ds: dlg=ds[0][0]; break
eds=[c for c in children(dlg) if c[2]=='Edit' and c[1]==1148]
u.SendMessageW(eds[0][0],0xC,0,ctypes.c_wchar_p(scen)); time.sleep(0.15)
u.PostMessageW(dlg,0x111,1,0); time.sleep(2.5)
# save as
u.PostMessageW(main,0x111,32777,0); time.sleep(1)
ds=[w for w in wins() if w[2]=='#32770' and w[3]]
print('dialogs',[(w[1],w[2]) for w in ds])
sdlg=ds[0][0]
for c in children(sdlg):
    if c[2] in ('Edit','Button','ComboBox','ComboBoxEx32','DUIViewWndClassName','DirectUIHWND'):
        print('CTRL',c)
p.terminate()
