"""거대 보스용: bk.py 초 출력 간격  지도의 붉은 표시로 순간이동해 공격"""
import sys,time,threading,struct; sys.path.insert(0,'tools')
import bot,mem,emu,math
import numpy as np
from PIL import Image
from scipy import ndimage
def reds(im):
    im=im.resize((960,540)) if im.size[0]!=960 else im
    a=np.asarray(im.convert('RGB').crop((759,2,943,186))).astype(int); r,g,b=a[...,0],a[...,1],a[...,2]
    k=(r>215)&(g<125)&(b<120)&(abs(g-b)<45); yy,xx=np.mgrid[:184,:184]; k&=(xx-92)**2+(yy-92)**2<74**2
    l,n=ndimage.label(k); return [((c[1]-92)/1.45,(c[0]-92)/1.45,s) for c,s in zip(ndimage.center_of_mass(k,l,range(1,n+1)),ndimage.sum(k,l,range(1,n+1))) if 25<s<300]
parts=bot.parts
def main(T,out,gap):
    threading.Thread(target=bot.heal,daemon=True).start(); S=[]; t0=time.time(); nx=0; n=0
    while time.time()-t0<T:
        U=bot.units(); me=[u for u in U if u['who']==0]
        for u in U:
            if u['who']<16: bot.ALLY[u['a']]=1
            elif u['hp']>1: mem.write(bot.h,u['a']+52,struct.pack('<f',1.0))
        im=emu.shot('shots/x.png'); n+=1
        if im and time.time()-t0>=nx: nx+=gap; S.append(im.resize((426,240)))
        if bot.hang(im): S.append(im.resize((426,240))); break
        if not me or not im: bot.tap('circle'); time.sleep(.3); continue
        if n%5==1:
            P=parts(); P and n%15==1 and print(P,flush=True)
        m=me[0]
        if m['br']: bot.tap('r',1.6); continue
        al=[u['p'][1] for u in U if 0<u['who']<16]; y0=min(al) if al and m['p'][1]>min(al)+18 else m['p'][1]
        R=reds(im); R.sort(key=lambda q:-q[2])
        if R:
            dx,dz,_=R[0]; a=n*1.1; r=float(sys.argv[4]) if len(sys.argv)>4 else 5
            bot.goto(m,m['p'][0]+dx+r*math.cos(a),y0+(1,5,1,10,3,16)[n%6],m['p'][2]+dz+r*math.sin(a))
            if 0: print([round(v,1) for v in m['p']],[round(q,1) for q in R[0]],len(R),flush=True)
        en=[u for u in U if u['who']==0xffffffff and u['hp']>0]
        if en and n%8<3:
            e=min(en,key=lambda u:sum((a-b)**2 for a,b in zip(u['p'],m['p']))); bot.goto(m,e['p'][0]+.8,e['p'][1]+.3,e['p'][2]+.8)
        if n%25==0: bot.burst()
        if n%6==5: bot.tap('square',1.8)
        else:
            for _ in range(3): bot.tap('square',.08,.12)
            for _ in range(3): bot.tap('l',.25,.1)
            bot.tap('triangle')
    if S:
        W=Image.new('RGB',(1278,(len(S)+2)//3*240)); [W.paste(s,(j%3*426,j//3*240)) for j,s in enumerate(S)]; W.save(out)
if __name__=='__main__': main(float(sys.argv[1]),sys.argv[2],float(sys.argv[3]))
