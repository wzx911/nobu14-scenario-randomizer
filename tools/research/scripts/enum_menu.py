import ctypes, ctypes.wintypes as wt
user32=ctypes.WinDLL('user32',use_last_error=True)
hwnd=3082814
hmenu=user32.GetMenu(hwnd)
print('hmenu',hmenu)
def dump(hmenu,indent=0):
    n=user32.GetMenuItemCount(hmenu)
    for i in range(n):
        buf=ctypes.create_unicode_buffer(256); user32.GetMenuStringW(hmenu,i,buf,256,0x400)
        mid=user32.GetMenuItemID(hmenu,i); sub=user32.GetSubMenu(hmenu,i)
        print(' '*indent, i, mid, repr(buf.value), 'sub' if sub else '')
        if sub: dump(sub,indent+2)
dump(hmenu)
