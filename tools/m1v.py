"""MPEG-1 영상의 한 줄 조각(slice)에서 일부 칸만 인트라로 바꿔 끼우기. 나머지 칸의 자료는 비트 그대로"""
import numpy as np
def rev(T): 
    D={(n,c):i for i,(c,n) in T.items()}; 
    k=sum(2.0**-n for n,c in D); assert k<=1.0001 and len(D)==len(T); return D
AI=dict(zip(range(1,36),[(1,1),(3,3),(2,3),(3,4),(2,4),(3,5),(2,5),(7,7),(6,7),(11,8),(10,8),(9,8),(8,8),(7,8),(6,8),(23,10),(22,10),(21,10),(20,10),(19,10),(18,10),(35,11),(34,11),(33,11),(32,11),(31,11),(30,11),(29,11),(28,11),(27,11),(26,11),(25,11),(24,11),(8,11),(15,11)]))
Q,F,B,P,I=16,8,4,2,1
TY={1:{I:(1,1),I|Q:(1,2)},2:{F|P:(1,1),P:(1,2),F:(1,3),I:(3,5),Q|F|P:(2,5),Q|P:(1,5),Q|I:(1,6)},
 3:{F|B:(2,2),F|B|P:(3,2),B:(2,3),B|P:(3,3),F:(2,4),F|P:(3,4),I:(3,5),Q|F|B|P:(2,5),Q|F|P:(3,6),Q|B|P:(2,6),Q|I:(1,6)}}
CBP=dict(enumerate([(1,9),(11,5),(9,5),(13,6),(13,4),(23,7),(19,7),(31,8),(12,4),(22,7),(18,7),(30,8),(19,5),(27,8),(23,8),(19,8),(11,4),(21,7),(17,7),(29,8),(17,5),(25,8),(21,8),(17,8),(15,6),(15,8),(13,8),(3,9),(15,5),(11,8),(7,8),(7,9),(10,4),(20,7),(16,7),(28,8),(14,6),(14,8),(12,8),(2,9),(16,5),(24,8),(20,8),(16,8),(14,5),(10,8),(6,8),(6,9),(18,5),(26,8),(22,8),(18,8),(13,5),(9,8),(5,8),(5,9),(12,5),(8,8),(4,8),(4,9),(7,3),(10,5),(8,5),(12,6)]))
MV=dict(enumerate([(1,1),(1,2),(1,3),(1,4),(3,6),(5,7),(4,7),(3,7),(11,9),(10,9),(9,9),(17,10),(16,10),(15,10),(14,10),(13,10),(12,10)]))
DL=dict(enumerate([(4,3),(0,2),(1,2),(5,3),(6,3),(14,4),(30,5),(62,6),(126,7),(254,8),(510,9),(511,9)])); DC=dict(enumerate([(0,2),(1,2),(2,2),(6,3),(14,4),(30,5),(62,6),(126,7),(254,8),(510,9),(1022,10),(1023,10)]))
_c=[[(3,2),(4,4),(5,5),(6,7),(38,8),(33,8),(10,10),(29,12),(24,12),(19,12),(16,12),(26,13),(25,13),(24,13),(23,13)]+[(x,14) for x in range(31,15,-1)]+[(x,15) for x in range(24,15,-1)],
 [(3,3),(6,6),(37,8),(12,10),(27,12),(22,13),(21,13)]+[(x,15) for x in range(31,24,-1)]+[(19,16),(18,16),(17,16),(16,16)],
 [(5,4),(4,7),(11,10),(20,12),(20,13)],[(7,5),(36,8),(28,12),(19,13)],[(6,5),(15,10),(18,12)],[(7,6),(9,10),(18,13)],[(5,6),(30,12),(20,16)],[(4,6),(21,12)],[(7,7),(17,12)],[(5,7),(17,13)],[(39,8),(16,13)],[(35,8),(26,16)],[(34,8),(25,16)],[(32,8),(24,16)],[(14,10),(23,16)],[(13,10),(22,16)],[(8,10),(21,16)]]+[[x] for x in [(31,12),(26,12),(25,12),(23,12),(22,12),(31,13),(30,13),(29,13),(28,13),(27,13),(31,16),(30,16),(29,16),(28,16),(27,16)]]
CO={(r,l+1):x for r,L in enumerate(_c) for l,x in enumerate(L)}; CO['esc']=(1,6); CO['eob']=(2,2)
rAI,rCBP,rMV,rDL,rDC,rCO=map(rev,(AI,CBP,MV,DL,DC,CO)); rTY={k:rev(v) for k,v in TY.items()}
ZZ=[0,1,8,16,9,2,3,10,17,24,32,25,18,11,4,5,12,19,26,33,40,48,41,34,27,20,13,6,7,14,21,28,35,42,49,56,57,50,43,36,29,22,15,23,30,37,44,51,58,59,52,45,38,31,39,46,53,60,61,54,47,55,62,63]
class R:
    def __init__(s,b): s.b=''.join(f'{x:08b}' for x in b); s.p=0
    def u(s,n): v=int(s.b[s.p:s.p+n],2) if n else 0; s.p+=n; return v
    def v(s,D):
        c=0
        for n in range(1,17):
            c=c*2+(s.b[s.p+n-1]=='1')
            if (n,c) in D: s.p+=n; return D[n,c]
        raise ValueError('vlc %d'%s.p)
bits=lambda c,n:format(c,f'0{n}b') if n else ''
def block(r,first):
    """계수 비트 통째로"""
    p=r.p
    if first and r.b[r.p]=='1': r.p+=2
    while 1:
        k=r.v(rCO)
        if k=='eob': return r.b[p:r.p]
        if k=='esc':
            r.p+=6; l=r.u(8)
            if l in(0,128): r.p+=8
        else: r.p+=1
def parse(body,t,ff,fb,W=60):
    """조각 → 칸 목록 {x,ty,q,mv,cbp,blk/dc}"""
    r=R(body); q=r.u(5); ex=''
    while r.u(1): r.p+=8
    x=-1; L=[]; pm=[[0,0],[0,0]]; dc=[1024]*3; mode=0
    while 1:
        if '1' not in r.b[r.p:r.p+23]: break
        inc=0
        while 1:
            k=r.v(rAI)
            if k==35: continue
            if k==34: inc+=33; continue
            inc+=k; break
        for j in range(inc-1 if x>=0 else 0):
            x+=1
            if t==2: pm=[[0,0],[0,0]]; L.append(dict(x=x,ty=0,q=q,mv=[(0,0),None],skip=1))
            else: L.append(dict(x=x,ty=mode,q=q,mv=[tuple(pm[0]) if mode&F else None,tuple(pm[1]) if mode&B else None],skip=1))
            dc=[1024]*3
        x+=inc if x<0 else 1
        ty=r.v(rTY[t])
        if ty&Q: q=r.u(5)
        m=dict(x=x,ty=ty&15,q=q,skip=0,mv=[None,None])
        for d,fl,f in ((0,F,ff),(1,B,fb)):
            if ty&fl:
                for c in (0,1):
                    a=r.v(rMV)
                    if a:
                        sg=r.u(1); z=((a-1)<<(f-1))+r.u(f-1)+1; z=-z if sg else z; n=pm[d][c]+z; lim=16<<(f-1)
                        pm[d][c]=(n+lim)%(2*lim)-lim
                m['mv'][d]=tuple(pm[d])
        if t==2 and not ty&F: pm=[[0,0],[0,0]]
        if ty&I:
            pm=[[0,0],[0,0]]; m['dc']=[]; m['blk']=[]
            for b in range(6):
                c=0 if b<4 else b-3; n=r.v(rDC if c else rDL)
                if n: e=r.u(n); dc[c]+=e if e>>(n-1) else e-(1<<n)+1
                m['dc'].append(dc[c]); m['blk'].append(block(r,0))
        else:
            dc=[1024]*3; mode=ty&12; cb=r.v(rCBP) if ty&P else 0; m['cbp']=cb; m['blk']=[block(r,1) if cb>>(5-b)&1 else None for b in range(6)]
        L.append(m)
    return L
def write(L,t,ff,fb):
    q=next(m['q'] for m in L if not m['skip']); o=[bits(q,5),'0']; dc=[1024]*3; pm=[[0,0],[0,0]]; inc=1; prev=None; mode=0
    for i,m in enumerate(L):
        ty=m['ty']
        if m['skip'] and 0<i<len(L)-1 and (t==2 or (not prev['ty']&I and prev['ty']&12==ty&12 and prev['mv']==m['mv'])):
            inc+=1; dc=[1024]*3
            if t==2: pm=[[0,0],[0,0]]
            prev=m; continue
        cb=m.get('cbp',0); blk=m.get('blk')
        if t==2 and not ty&I and not ty&(F|P): ty|=F; m=dict(m,mv=[(0,0),None])
        if m['q']!=q and ty&(I|P): ty|=Q
        while inc>33: o.append(bits(8,11)); inc-=33
        o.append(bits(*AI[inc])); inc=1; o.append(bits(*TY[t][ty]))
        if ty&Q: q=m['q']; o.append(bits(q,5))
        for d,fl,f in ((0,F,ff),(1,B,fb)):
            if ty&fl:
                for c in (0,1):
                    lim=16<<(f-1); z=(m['mv'][d][c]-pm[d][c]+lim)%(2*lim)-lim; pm[d][c]=m['mv'][d][c]
                    if z==0: o.append('1')
                    else: a=abs(z)-1; o+= [bits(*MV[(a>>(f-1))+1]),'1' if z<0 else '0',bits(a&((1<<(f-1))-1),f-1)]
        if t==2 and not ty&F: pm=[[0,0],[0,0]]
        if ty&I:
            pm=[[0,0],[0,0]]
            for b in range(6):
                c=0 if b<4 else b-3; e=m['dc'][b]-dc[c]; dc[c]=m['dc'][b]; n=abs(e).bit_length(); o.append(bits(*(DC if c else DL)[n])); 
                if n: o.append(bits(e if e>0 else e+(1<<n)-1,n))
                o.append(blk[b])
        else:
            dc=[1024]*3
            if ty&P: o.append(bits(*CBP[cb])); o+=[x for x in blk if x]
        prev=m
    s=''.join(o); s+='0'*(-len(s)%8); return int(s,2).to_bytes(len(s)//8,'big')
_n=np.arange(8); DCT=np.array([[np.sqrt((1 if k==0 else 2)/8)*np.cos((2*n+1)*k*np.pi/16) for n in _n] for k in _n])
def coefs(lv):
    o=[];r=0
    for v in lv:
        v=int(v)
        if v==0: r+=1; continue
        a=min(abs(v),255); v=a if v>0 else -a
        if (r,a) in CO: o.append(bits(*CO[r,a])+('1' if v<0 else '0'))
        else: o.append('000001'+bits(r,6)+(bits(v&255,8) if a<128 else ('00000000' if v>0 else '10000000')+bits(v&255,8)))
        r=0
    return ''.join(o)+'10'
def intra(x,Y,U,V,q,W):
    """Y16×16,U8×8,V8×8 → 인트라 칸"""
    ps=(Y[:8,:8],Y[:8,8:],Y[8:,:8],Y[8:,8:],U,V); mx=max(np.abs(8*(DCT@b.astype(float)@DCT.T).reshape(-1)[ZZ][1:]/W[1:]).max() for b in ps); q=min(31,max(q,int(np.ceil(mx/254))))
    dc=[];blk=[]
    for b in (Y[:8,:8],Y[:8,8:],Y[8:,:8],Y[8:,8:],U,V):
        c=DCT@b.astype(float)@DCT.T; dc.append(int(np.clip(round(c[0,0]),8,2040))); z=c.reshape(-1)[ZZ][1:]; blk.append(coefs(np.round(8*z/(q*W[1:]))))
    return dict(x=x,ty=I,q=q,skip=0,mv=[None,None],dc=dc,blk=blk)
