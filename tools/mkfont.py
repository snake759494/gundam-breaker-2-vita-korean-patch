"""한글 글꼴: 원본 DFHeiSeiGothicW7 에서 2수준 한자를 빼고 한글을 넣음 → out/items_font.pkl"""
import sys,struct,pickle,glob,math; sys.path.insert(0,'tools')
from full import v
from PIL import Image,ImageDraw,ImageFont
import numpy as np
def H(s):
    h=37
    for c in s.encode(): h=(h*37+c)&0xffffffff
    return h
FT,TX=0xadd2e39f,0xfc397bb3; N='GP/ui/font/DFHeiSeiGothicW7'
def load(name):
    d=v.get((FT,H(name+'_table'))); nf,n=struct.unpack_from('<2I',d); R=[]
    for r in range(n):
        c=struct.unpack_from('<9I',d,8+36*r); q=lambda f,x:struct.unpack_from(f,d,x&0x7fffff)[0]
        R.append([struct.pack('>I',q('<I',c[0]))]+[q('<i',x) for x in c[1:4]]+[q('<f',x) for x in c[4:]])
    t=v.get((TX,H(name+'_0'))); w,h=struct.unpack_from('<2H',t)
    return R,t,np.frombuffer(t,np.uint8,w*h,12).reshape(h,w)
def tab(R):
    n=len(R); o=8+36*n; c=bytearray(); val=bytearray()
    for r in R:
        for j,x in enumerate(r):
            c+=struct.pack('<I',(0x80800000 if j>=4 else 0x40800000)|(o+len(val)))
            val+= x[::-1] if j==0 else struct.pack('<f' if j>=4 else '<i',x)
    return struct.pack('<2I',9,n)+c+val
def ch(b):
    try: return b.rstrip(b'\0').decode() or '\0'
    except Exception: return '\0'
def lvl2(c):
    try: b=c.encode('cp932')
    except Exception: return ord(c)>=0x4e00
    return 0x4e00<=ord(c)<0xa000 and b[0]>=0x98 and b>=b'\x98\x9f'
K=8; PAD=3
def render(c,font,adv,dy):
    """(셀 그림, w,h,xoff,yoff)"""
    S=36; im=Image.new('L',(S*K,S*K),0); d=ImageDraw.Draw(im)
    a=font.getlength(c)/K; x0=8+(adv-a)/2; base=26+dy
    d.text((x0*K,base*K),c,font=font,fill=255,anchor='ls')
    F8=np.asarray(im); F=F8.astype(np.float32)/255
    r=int(1.7*K); y,x=np.ogrid[-r:r+1,-r:r+1]; 
    import cv2; cv2.setNumThreads(1)
    O=cv2.dilate(F8,((x*x+y*y)<=r*r).astype(np.uint8)).astype(np.float32)/255
    O=cv2.blur(O,(K*3//2,K*3//2)); Fb=cv2.blur(F,(5,5))
    ds=lambda a:a.reshape(S,K,S,K).mean((1,3))
    f=ds(Fb); o=np.minimum(1,ds(O)*1.02)
    p=np.clip(125*o+128*f,0,253).round().astype(np.uint8)
    q=f>0.12; ys=np.flatnonzero(q.any(1)); xs=np.flatnonzero(q.any(0))
    y0,y1,xa,xb=ys[0],ys[-1]+1,xs[0],xs[-1]+1
    return p[y0-PAD:y1+PAD,xa-PAD:xb+PAD],xb-xa,y1-y0,xa-8,26-y0
def main(ttf='../NanumSquareNeo-dEb.ttf',size=19,adv=17,dy=0):
    R,t,A=load(N); used=set()
    for f in glob.glob('text/ko/*.txt'): used|=set(open(f,encoding='utf8').read())
    han=set()
    for a in range(0xb0,0xc9):
        for b in range(0xa1,0xff): han.add(bytes([a,b]).decode('euc-kr'))
    han|={c for c in used if '가'<=c<='힣'}
    have=set(); G=[]
    for r in R:
        c=ch(r[0])
        if lvl2(c) and c not in used: continue
        have.add(c); x,y,w,h=r[2],r[3],int(r[4]),int(r[5])
        if c==' ': r[8]=6.0
        G.append((r[0],A[max(0,y-3):y+h+3,max(0,x-3):x+w+3],w,h,*r[6:]))
    font=ImageFont.truetype(ttf,int(size*K))
    miss=[c for c in used if c not in have and c not in han and c>' ']
    for c in sorted(han)+sorted(miss):
        b=c.encode(); a=adv if c in han else max(5,round(font.getlength(c)/K))
        G.append((b.ljust(4,b'\0'),*[z for z in render(c,font,a,dy)],a))
    W=2048; T=np.zeros((W,W),np.uint8); x=y=1; rh=0; out=[]
    G=sorted(range(len(G)),key=lambda i:0) and G
    for g in G:
        im,w,h,xo,yo,ad=g[1],*g[2:]; ph,pw=h+6,w+6
        if x+pw>W-1: x=1; y+=rh; rh=0
        assert y+ph<W,'넘침'
        T[y+ph-im.shape[0]:y+ph,x+pw-im.shape[1]:x+pw]=im; out.append([g[0],0,x+3,y+3,float(w),float(h),float(xo),float(yo),float(ad)]); x+=pw; rh=max(rh,ph)
    print('글자',len(out),'한글',len(han),'없던 글자',''.join(miss),'끝 y',y+rh)
    pickle.dump({(FT,H(N+'_table')):tab(out),(TX,H(N+'_0')):t[:12]+T.tobytes()},open('out/items_font.pkl','wb'))
    return T,out
if __name__=='__main__':
    R,t,A=load(N); d=v.get((FT,H(N+'_table'))); assert tab(R)==d,'표 왕복 다름'
    T,o=main(*( [sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4])] if len(sys.argv)>4 else []))
    D={ch(r[0]):r for r in o}
    def line(s):
        L=np.zeros((30,900),np.uint8); x=6
        for c in s:
            r=D[c]; a,b,w,h=r[2]-3,r[3]-3,int(r[4])+6,int(r[5])+6; X=int(x+r[6]-3); Y=int(22-r[7]-3)
            L[Y:Y+h,X:X+w]=np.maximum(L[Y:Y+h,X:X+w],T[b:b+h,a:a+w]); x+=r[8]
        return L
    S=['ミッションカウンターでは受注/変更のほか、クリア報酬の確認','미션 카운터에서는 수주/변경 외에 클리어 보상도 확인합니다','出撃準備 출격 준비 ガンプラ 건프라 ABC 123 (!) 챔뤼퀭','기체 내구도가 0이 되면 리부트 대기 상태가 됩니다. 「빔 라이플」']
    Image.fromarray(np.vstack([line(s) for s in S])).resize((1800,240),2).save('shots/font.png')
