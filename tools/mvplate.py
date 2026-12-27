"""영상에 박힌 이름표(ルル 등)를 한글로 → 에뮬 폴더에 씀. mvplate.py 이름…  (자막도 함께 넣음)"""
import sys,os,struct,re,time,cv2,numpy as np; sys.path.insert(0,'tools')
import usm,mvsub,m1v
from draw import cover,place,ds
KO=['베로니카','발터','루슬란','칼레비','룰루','매덕','쇼마','에이나르','레아']
SRC=[('mov108020',100),('mov108020',200),('mov108020',600),('mov120020',600),('mov120020',440),('mov120020',540),('mov144050',600),('mov145000',620),('mov145120',1350)]
OKN=dict(mov108020=(0,1,2),mov127020=(0,1),mov120020=(3,4,5),mov144050=(3,6,7),mov145000=(4,6,7),mov145120=(3,6,7,8))
LG=dict(mov145120=(2540,2660))  # 로고 장면
X0,Y0=48,432; X1,X2=84-X0,148-X0; T0,T1=9,21; Kn=np.array([.114,.587,.299],np.float32)
def frames(b):
    c=cv2.VideoCapture(f't/{b}.264'); S=[]
    while 1:
        r,x=c.read()
        if not r: return np.array(S)
        S.append(x[432:464,48:192])
def clean(a):
    a=a.astype(np.float32); L=np.median(a[:,X1-9:X1],1); R=np.median(a[:,X2:X2+9],1); w=np.linspace(0,1,X2-X1)[None,:,None]; o=a.copy(); o[T0:T1,X1:X2]=(L[:,None]*(1-w)+R[:,None]*w)[T0:T1]; return o
def ink(a): c=clean(a); return ((c-a)@Kn)[T0:T1,X1:X2],c
_cr={}
def crop(b):
    if b not in _cr: _cr[b]=np.load(f't/c_{b}.npy') if os.path.exists(f't/c_{b}.npy') else frames(b)
    return _cr[b]
TP=[]
for b,i in SRC: v=np.median([ink(x)[0] for x in crop(b)[i-6:i+7]],0); TP.append(np.clip(v,0,None))
def kmask(t):
    A=cover(t,'E',10.6,56,sp=.3); F=np.clip(ds(place((32,144),*A,116.2-X0,10,20.4,'c')),0,1); g=cv2.GaussianBlur(F,(0,0),1.1); return np.clip(np.maximum(np.minimum(1,F*1.25)*.96,g*.7),0,1)
KM=[kmask(t) for t in KO]
def detect(S,al=range(9)):
    """화면마다 (이름, 세기) 또는 None"""
    N=[t/np.linalg.norm(t) for t in TP]; n=len(S); Z=np.zeros((n,len(TP)),np.float32); G=np.zeros((n,len(TP)),np.float32)
    for i,a in enumerate(S):
        v,c=ink(a); q=np.linalg.norm(v)
        if q<18: continue
        for j in al: d=float((v*TP[j]).sum()); Z[i,j]=d/q/np.linalg.norm(TP[j]); G[i,j]=d/(TP[j]**2).sum()
    k=Z.argmax(1); ok=(Z.max(1)>.88)&(G[np.arange(n),k]>.5); R=[None]*n; C=np.flatnonzero(ok)
    for i in range(n):
        if ok[i]: R[i]=(int(k[i]),float(G[i,k[i]]),float(Z[i,k[i]])); continue
        if Z[i].max()<.4 or not len(C): continue
        m=C[np.abs(C-i).argmin()]; j=int(k[m])
        if abs(m-i)<=8 and Z[i,j]>.55 and Z[i,j]>=Z[i].max()-.02 and G[i,j]>.05: R[i]=(j,float(G[i,j]),float(Z[i,j]))
    return R
def paint(a,k,s):
    v,c=ink(a); s=min(s,1); red=k<3; ic=np.array([4,2,36] if red else [44,14,0],np.float32); m=(KM[k]*s)[:,:,None]; return c*(1-m)+np.minimum(ic,c)*m
def yuv(a):
    B,G,R=[a[:,:,i] for i in range(3)]; Y=16+.257*R+.504*G+.098*B; U=128-.148*R-.291*G+.439*B; V=128+.439*R-.368*G-.071*B
    h=lambda z:z.reshape(z.shape[0]//2,2,-1,2).mean((1,3)); return Y,h(U),h(V)
def logo(b):
    if b not in LG: return {}
    a,z=LG[b]; c=cv2.VideoCapture(f't/{b}.264'); O={}
    for i in range(z):
        x=c.read()[1]
        if i<a: continue
        g=x[320:368,384:592].astype(np.float32); w=(g.min(2)>150)
        v=w[11:38].copy(); xs=np.flatnonzero(v[:, :194].any(0)); ys=np.flatnonzero(v[:, 12:190].sum(1)>2)
        if len(xs)<60 or len(ys)<8: continue
        # 가나 덩어리: 왼쪽 영문과 떨어진 곳부터
        q=xs[xs<13]; gap=np.flatnonzero(np.diff(xs)>4); gap=[k for k in gap if xs[k]<12]; st=xs[gap[-1]+1] if gap else xs[0]
        O[i]=(g,int(st),int(xs[-1]),int(ys[0])+11,int(ys[-1])+11)
    I=sorted(O); M=np.array([O[i][1:] for i in I],float); F=np.array([np.median(M[max(0,k-6):k+7],0) for k in range(len(I))]); ok=np.abs(M-F).max(1)<5; F=np.array([[np.polyval(np.polyfit(np.array(I)[ok],M[ok][:,j],2),i) for j in range(4)] for i in I]); Z=dict(zip(I,F)); print('로고',len(I),ok.sum(),F[0].round(1),F[-1].round(1),[I[k] for k in np.flatnonzero(~ok)]); R={}
    for i in [q for q in O if q>2552]:
        if np.abs(np.array(O[i][1:])-Z[i]).max()>9: continue
        g=O[i][0]; x0,x1,y0,y1=Z[i]; y0=min(y0,y1-.13*(x1-x0)); a0,a1=max(4,int(x0)-5),min(203,int(x1)+7); b0,b1=int(y0)-2,int(y1)+4
        l=np.median(g[:,a0-4:a0],1); r=np.median(g[:,a1:a1+4],1); w=np.linspace(0,1,a1-a0)[None,:,None]; h=g.copy(); h[b0:b1,a0:a1]=(l[:,None]*(1-w)+r[:,None]*w)[b0:b1]
        A=cover('건담 브레이커','E',(y1-y0)*.93,x1-x0,sp=.6,ital=.2); F=np.clip(ds(place((48,208),*A,(x0+x1+1)/2,y0,y1+1,'c')),0,1)[:,:,None]; R[i]=yuv(h*(1-F)+np.array([255,250,245],np.float32)*F)
    return R
def run(b):
    src=bytearray(open(f'base/movie/{b}.usm','rb').read())
    for p,x in mvsub.patch(f'base/movie/{b}.usm'): src[p:p+len(x)]=x
    S=crop(b); D=detect(S,OKN[b]); LO=logo(b); print(b,sum(d is not None for d in D),[(KO[k],sum(d is not None and d[0]==k for d in D)) for k in range(len(KO))])
    out=bytearray(); mp={}; p=0; base=-1; mxp=0; W=None; grow=0; cnt=0; gop=0; last=-1; d=rg=None
    while p<len(src):
        n,h,pad=struct.unpack('>IHH',src[p+4:p+12]); mp[p]=len(out); ch=bytes(src[p:p+8+n])
        if ch[:4]==b'@SFV' and ch[15]&3==0:
            x=ch[8+h:8+n-pad]; o=[m.start() for m in re.finditer(b'\0\0\1',x)]+[len(x)]; new=bytearray(x[:o[0]]); L=None; ch2=False
            for a,e in zip(o,o[1:]):
                c=x[a+3]; u=x[a:e]
                if c==0xb3: 
                    bt=''.join(f'{z:08b}' for z in u[4:140]); assert bt[62]=='1'; W=np.zeros(64); W[:]=[int(bt[63+8*i:71+8*i],2) for i in range(64)]
                if c==0xb8: gop=cnt
                if c==0:
                    bt=''.join(f'{z:08b}' for z in u[4:10]); tr=int(bt[:10],2); t=int(bt[10:13],2); ff=int(bt[30:33],2) if t>1 else 0; fb=int(bt[34:37],2) if t>2 else 0; i=gop+tr; cnt+=1; d=D[i] if i<len(D) else None
                    rg=None
                    if d: im=yuv(paint(S[i],d[0],d[1])); rg=(0x1c,2,X0,5,10)
                    if i in LO: im=LO[i]; rg=(0x15,3,384,24,37)
                elif rg and rg[0]<=c<rg[0]+rg[1]:
                    M=m1v.parse(u[4:],t,ff,fb); r=(c-rg[0])*16
                    for q in range(rg[3],rg[4]):
                        X=q*16-rg[2]; M[q]=m1v.intra(q,im[0][r:r+16,X:X+16],im[1][r//2:r//2+8,X//2:X//2+8],im[2][r//2:r//2+8,X//2:X//2+8],7,W)
                    u=u[:4]+m1v.write(M,t,ff,fb); ch2=True
                new+=u
            if ch2:
                while len(new)%4: new+=b'\0'
                y=bytes(new); pd=-(8+h+len(y))%32; grow+=len(y)-len(x); ch=ch[:4]+struct.pack('>IHH',h+len(y)+pd,h,pd)+ch[12:8+h]+y+bytes(pd)
            mxp=max(mxp,len(new))
        out+=ch; p+=8+n
    # 머리: 파일 크기·찾기표
    N0,N1=len(src),len(out); i=out.find(struct.pack('>I',N0),0,2048); print('크기',N0,N1,'자리',i,'가장 큰 화면',mxp,'늘어남',grow)
    if i>0: out[i:i+4]=struct.pack('>I',N1)
    j=out.find(b'VIDEO_SEEKINFO'); p=mp[max(q for q in mp if mp[q]<j)]; z=p+32; n=struct.unpack('>I',out[p+4:p+8])[0]; k=0
    ro=struct.unpack('>H',out[z+10:z+12])[0]+8; w,rn=struct.unpack('>HI',out[z+26:z+32]); assert w==16,w
    for r in range(rn):
        a=z+ro+r*16; v=struct.unpack('>Q',out[a:a+8])[0]
        if v in mp: out[a:a+8]=struct.pack('>Q',mp[v]); k+=1
    print('찾기표',k,'/',rn); assert k==rn
    open(usm.D+b+'.usm','wb').write(out)
if __name__=='__main__':
    for b in sys.argv[1:]: t=time.time(); run(b); print(round(time.time()-t))
