"""점검용 자동 진행: bot.py 초 출력 [간격] [가는방향글자]  적에게 순간이동해 공격, 적이 없으면 앞으로 가며 문 열기(□ 길게)"""
import sys,struct,time,threading; sys.path.insert(0,'tools')
import mem,god,emu
import numpy as np
from PIL import Image
h=god.h; H=emu.hwnd()
VT=next((v for v in (0x818a89b4,0x818a99b4) if any((mem.read(h,b,s) or b"").find(struct.pack("<I",v))>=0 for b,s in mem.regions(h) if 0x481000000<=b<0x488000000)),0x818a99b4)
def dn(k,down=True):
    vk=emu.VK[k]; sc=emu.u32.MapVirtualKeyW(vk,0); ext=1<<24 if vk in(0x25,0x26,0x27,0x28) else 0
    emu.u32.PostMessageW(H,0x100 if down else 0x101,vk,1|(sc<<16)|ext|(0 if down else 3<<30))
def tap(k,t=.1,a=.12): dn(k); time.sleep(t); dn(k,False); time.sleep(a)
def units(lo=0x481000000,hi=0x487000000):
    O=[]
    for b,s in mem.regions(h):
        if b+s<=lo or b>=hi: continue
        b0=max(b,lo); d=mem.read(h,b0,min(b+s,hi)-b0) or b''; a=np.frombuffer(d[:len(d)//4*4],'<u4'); f=a.view('<f4')
        i=np.flatnonzero(a==VT); i=i[i+20<len(a)]
        with np.errstate(invalid='ignore'): k=i[(f[i+12]>=50)&(f[i+12]<1e7)&((a[i+2]==0xbf800000)|((a[i+2]==0)&(a[i+5]==0)))&(a[i+4]!=4096)&(np.abs(f[i+8])+np.abs(f[i+10])>0)]
        for j in k:
            j=int(j); O.append(dict(a=b0+j*4,who=int(a[j+5]),br=a[j+2]==0,p=[float(x) for x in f[j+8:j+11]],mx=float(f[j+12]),hp=float(f[j+13])))
    return O
def goto(u,x,y,z):
    for _ in range(3):
        for o in (0x3a0,0x390,0x100,0xf0,0xe0): mem.write(h,u['a']-o,struct.pack('<3f',x,y,z))
        time.sleep(.03)
def icon(im):
    """지도 위 문 표시 → 내 자리에서 (dx,dz)"""
    im=im.resize((960,540)) if im.size[0]!=960 else im
    a=np.asarray(im.convert('RGB').crop((759,2,943,186))).astype(int); r,g,b=a[...,0],a[...,1],a[...,2]
    k=((b>205)&(b-r>105)&(b-g>30)&(g>60)).astype(float); yy,xx=np.mgrid[:184,:184]; D=(xx-92)**2+(yy-92)**2; k[D>88**2]=0; hu=(b-g<62)&(D<46**2); k[hu]=0
    c=k.cumsum(0).cumsum(1); c=np.pad(c,((1,0),(1,0))); n=15; w=c[n:,n:]-c[:-n,n:]-c[n:,:-n]+c[:-n,:-n]
    if w.max()<55: return None
    y,x=np.unravel_index(w.argmax(),w.shape); return ((x+7-92)/1.45,(y+7-92)/1.45)
_HT=np.asarray(Image.open('tools/hang.png').convert('L')).astype(float).ravel()
def hang(im):
    '''행거 화면인가'''
    if not im: return False
    a=np.asarray(im.convert('L').resize((426,240)).crop((20,6,170,24))).astype(float).ravel(); return float(np.corrcoef(a+1e-6*np.arange(a.size),_HT)[0,1])>.75
import os; ATK=float(os.environ.get('ATKV','3e5')); HP=float(os.environ.get('HPV','9e5')); ALLY={}
def atk(a):
    '''플레이어 공격력만, 원래 값이 공격력다운 수일 때만'''
    if struct.unpack('<I',mem.read(h,a+20,4))[0]!=0: return
    v=[struct.unpack('<f',mem.read(h,a+o,4))[0] for o in (0x11f8,0x13dc)]
    if all(10<=x<=20000 or x==ATK for x in v): [mem.write(h,a+o,struct.pack('<f',ATK)) for o in (0x11f8,0x13dc)]
def heal():
    """아군 체력·공격력을 계속 채움"""
    while 1:
        for a in list(ALLY):
            try:
                if struct.unpack('<I',mem.read(h,a,4) or b'\0'*4)[0]!=VT: ALLY.pop(a,None); continue
                if struct.unpack('<f',mem.read(h,a+52,4))[0]<=0: ALLY.pop(a,None); continue
                mem.write(h,a+48,struct.pack('<2f',HP,HP)); atk(a)
            except Exception: ALLY.pop(a,None)
        time.sleep(.05)
def parts(write=True):
    '''거대 보스 부위: [누적피해,0,누적피해,0,기준,0,2,0.015] 를 찾아 기준 직전으로'''
    O=[]
    for b,s in mem.regions(h):
        if not 0x481000000<=b<0x488000000: continue
        d=mem.read(h,b,s) or b''; a=np.frombuffer(d[:len(d)//4*4],'<u4'); f=a.view('<f4')
        if len(a)<20: continue
        with np.errstate(all='ignore'): k=np.flatnonzero((f[7:-8]>.005)&(f[7:-8]<.2)&(np.abs(f[8:-7]-.25)<.2)&(f[6:-9]>=1)&(f[6:-9]<=60)&(f[3:-12]==0)&(f[1:-14]==0)&(f[4:-11]>=100)&(f[4:-11]<60000)&(f[:-15]>=0)&(f[:-15]==f[2:-13]))
        for i in k:
            i=int(i); O.append((hex(b+i*4),float(f[i]),float(f[i+4]),int(a[i+6])))
            if write and f[i]<f[i+4]-1: mem.write(h,b+i*4,struct.pack('<f',float(f[i+4])-1)); mem.write(h,b+i*4+8,struct.pack('<f',float(f[i+4])-1))
    return O
def burst():
    import touch; touch.touch(480,500,.3)
if __name__=='__main__':
    T=float(sys.argv[1]); out=sys.argv[2]; gap=float(sys.argv[3]) if len(sys.argv)>3 else 4
    threading.Thread(target=heal,daemon=True).start(); S=[]; t0=time.time(); nx=0; log=[]; n0=0; CT={}
    while time.time()-t0<T:
        try: U=units()
        except Exception: U=[]
        me=[u for u in U if u['who']==0]; en=[u for u in U if u['who']==0xffffffff and u['hp']>0 and not 7<=CT.get(u['a'],0)<30]
        for a in CT:
            if CT[a]>=7: CT[a]+=1
        for u in U:
            if u['who']<16:
                if u['hp']>0: ALLY[u['a']]=1
            elif u['hp']>1: mem.write(h,u['a']+52,struct.pack('<f',1.0))
        nk=len(log)
        if nk%6==1: parts()
        if me and nk%40==39: burst()
        if me and me[0]['br']: tap('r',1.6)
        elif me and en and nk%17==16: tap('square',1.8)
        elif me and en:
            m=me[0]; e=min(en,key=lambda u:sum((a-b)**2 for a,b in zip(u['p'],m['p'])))
            CT[e['a']]=CT.get(e['a'],0)+1 if CT.get(e['a'],0)<30 else 0
            goto(m,e['p'][0]+.8,e['p'][1]+.3,e['p'][2]+.8)
            for _ in range(4): tap('square',.08,.12)
            tap('triangle')
        elif me:
            im=emu.shot('shots/x.png')
            if hang(im): S.append(im.resize((426,240))); print('행거'); break
            d=im and icon(im)
            if d:
                import tri,land
                n0+=1; m=me[0]; r=(d[0]**2+d[1]**2)**.5; t=None
                if r>41:
                    P=[(m['p'],d)]; q=land.land(m['p'][0]-d[1]/r*(12 if n0%2 else -12),m['p'][2]+d[0]/r*(12 if n0%2 else -12),(m['p'][1]+4,m['p'][1]+12)); d2=q and tri.ic(3)
                    if d2 and tri.me():
                        t=tri.tri(P+[(tri.me()['p'],d2)]); L=((t[0]-m['p'][0])**2+(t[1]-m['p'][2])**2)**.5
                        if not 35<L<400 or (t[0]-m['p'][0])*d[0]+(t[1]-m['p'][2])*d[1]<0: t=None
                    if t is None: t=(m['p'][0]+d[0],m['p'][2]+d[1])
                else: t=(m['p'][0]+d[0],m['p'][2]+d[1])
                y=m['p'][1]; q=land.land(float(t[0]),float(t[1]),(y+2,y+8,y+16,y+30)); print('목표',[round(float(v)) for v in t],q and [round(v) for v in q]); tap('square',1.6)
            elif nk%3==2:   # 표시가 없으면 둘레로 옮겨 봄
                import land,math
                y=me[0]['p'][1]; g=nk*1.7; land.land(me[0]['p'][0]+22*math.cos(g),me[0]['p'][2]+22*math.sin(g),(y+2,y+8,y+16)); tap('square',1.6)
            else: dn('lw'); tap('square',1.2); tap('cross',.3); dn('lw',False)
            tap('circle')
        else: tap('circle'); time.sleep(.4)
        log.append((len(me),len(en)))
        if time.time()-t0>=nx:
            nx+=gap; im=emu.shot('shots/x.png'); im and S.append(im.resize((426,240)))
    print(log)
    if S:
        W=Image.new('RGB',(1278,(len(S)+2)//3*240)); [W.paste(s,(j%3*426,j//3*240)) for j,s in enumerate(S)]; W.save(out)
