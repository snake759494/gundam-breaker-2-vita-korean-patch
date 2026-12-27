"""seq.py 출력 간격 키... : 키마다 누르고 찍어 이어붙임(wN=기다림, sN=찍기 여러 번)"""
import sys,time; sys.path.insert(0,'tools')
import emu,ctypes
from PIL import Image
def main(out,gap,ks,wd=426):
    S=[]; h=emu.hwnd(); t0=time.time()
    if not h: print('창 없음'); return
    for k in ks:
        if time.time()-t0>95: print('시간 끝, 남은 키',k); break
        if k[0]=='w' and k[1:].replace('.','').isdigit(): time.sleep(float(k[1:])); continue
        if ':' in k:   # 키:초 = 길게
            import bot; a,t=k.split(':'); [bot.dn(x) for x in a.split('+')]; time.sleep(float(t)); [bot.dn(x,False) for x in a.split('+')]
        elif k!='-':
            a=k.split('*'); emu.key(a[0],n=int(a[1]) if len(a)>1 else 1)
        time.sleep(gap); S.append((emu.shot('shots/x.png') or Image.new('RGB',(960,540))).resize((wd,wd*9//16)))
    if not S: return
    c=2 if wd>500 else 3; W=Image.new('RGB',(wd*c,(len(S)+c-1)//c*wd*9//16)); [W.paste(s,(i%c*wd,i//c*(wd*9//16))) for i,s in enumerate(S)]; W.save(out)
    b=ctypes.create_unicode_buffer(256);emu.u32.GetWindowTextW(h,b,256);print(b.value)
import os; main(sys.argv[1],float(sys.argv[2]),sys.argv[3:],int(os.environ.get('WD','426')))
