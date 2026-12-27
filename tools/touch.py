"""touch.py x y [초] : 게임 화면(960x544) 좌표를 창 메시지로 터치"""
import sys,time,ctypes,ctypes.wintypes as W; sys.path.insert(0,'tools')
import emu
def touch(x,y,t=.3):
    h=emu.hwnd(); r=W.RECT(); emu.u32.GetClientRect(h,ctypes.byref(r)); k=min(r.right/960,r.bottom/544); ox=(r.right-960*k)/2; oy=r.bottom-544*k
    X,Y=int(ox+x*k),int(oy+y*k); lp=Y<<16|X
    emu.u32.PostMessageW(h,0x200,0,lp); time.sleep(.05); emu.u32.PostMessageW(h,0x201,1,lp); time.sleep(t); emu.u32.PostMessageW(h,0x202,0,lp); return r.right,r.bottom,X,Y
if __name__=='__main__': print(touch(float(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]) if len(sys.argv)>3 else .3))
