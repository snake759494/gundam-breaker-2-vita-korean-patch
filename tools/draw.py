"""그림 글자 한글화: 원본에서 글자 자리·색을 재어 다시 그림 → img/ko/*.png, out/items_tex.pkl"""
import sys,pickle,os; sys.path.insert(0,'tools')
import numpy as np,cv2,tex
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1); K=8
FN={'E':'../NanumSquareNeo-dEb.ttf','H':'../NanumSquareNeo-eHv.ttf','B':'../NanumSquareNeo-cBd.ttf'}
_f={}
def font(w,s):
    k=(w,s); 
    if k not in _f: _f[k]=ImageFont.truetype(FN[w],s)
    return _f[k]
def cover(txt,wt,hpx,maxw,sp=0,ital=0):
    """잉크 높이 hpx(한글 '가' 높이 기준) 글자 덮개(고해상 K배). 폭이 maxw 넘으면 가로로 줄임"""
    f=font(wt,int(round(hpx*K/0.835)))
    xs=[];x=0
    for c in txt: xs.append(x); x+=f.getlength(c)+(sp*K if c!=' ' else 0)
    W=int(x-sp*K)+K*4; H=int(hpx*K*1.9)
    im=Image.new('L',(W+K*4,H),0); d=ImageDraw.Draw(im); base=int(hpx*K*1.3)
    for c,a in zip(txt,xs): d.text((a+K*2,base),c,font=f,fill=255,anchor='ls')
    b=d.im.getbbox(); A=np.asarray(im); g=f.getbbox('가',anchor='ls')
    A=A[:,b[0]:b[2]]; top,bot=base+g[1],base+g[3]
    if A.shape[1]>maxw*K: A=cv2.resize(A,(int(maxw*K),A.shape[0]),interpolation=cv2.INTER_AREA)
    if ital:
        h=A.shape[0]; M=np.float32([[1,-ital,ital*bot],[0,1,0]]); A=cv2.warpAffine(A,M,(A.shape[1]+int(ital*bot)+4,h))
    return A,top,bot
def place(shape,A,top,bot,x,y0,y1,al):
    """잉크 위아래를 y0..y1 가운데에 맞춰 놓은 덮개(0~1)"""
    H,W=shape; C=np.zeros((H*K,W*K),np.float32); w=A.shape[1]
    X={'l':x*K,'c':x*K-w/2,'r':x*K-w}[al]; Y=(y0+y1)/2*K-(top+bot)/2; X,Y=int(round(X)),int(round(Y))
    a0=max(0,-Y);b0=max(0,-X); h=min(A.shape[0]-a0,H*K-max(0,Y)); ww=min(w-b0,W*K-max(0,X))
    C[max(0,Y):max(0,Y)+h,max(0,X):max(0,X)+ww]=A[a0:a0+h,b0:b0+ww]/255.
    return C
def ds(C): h,w=C.shape; return C.reshape(h//K,K,w//K,K).mean((1,3))
def lum(a): return a[:,:,:3].astype(np.float32).max(2)
def box(m):
    y=np.flatnonzero(m.any(1)); x=np.flatnonzero(m.any(0)); return x[0],y[0],x[-1]+1,y[-1]+1
def rowcol(a,m,y0,y1):
    """줄마다 글자 속 색(밝은 쪽 중앙값), 빈 줄은 이웃으로 메움"""
    L=lum(a); out=np.full((a.shape[0],3),np.nan)
    for y in range(y0,y1):
        r=np.flatnonzero(m[y]); 
        if len(r)<2: continue
        q=r[L[y,r]>=np.percentile(L[y,r],60)]; out[y]=np.median(a[y,q,:3],0)
    ys=np.flatnonzero(~np.isnan(out[:,0]))
    for c in range(3): out[:,c]=np.interp(np.arange(len(out)),ys,out[ys,c])
    return out
def glow_text(a,txt,reg=None,al='l',wt='E',th=.45,h=None,maxr=None,sp=0,x=None,dy=0,vg=7,ga=.16):
    """검은 바탕에 빛나는 글자"""
    H,W=a.shape[:2]; X0,Y0,X1,Y1=reg or (0,0,W,H); S=a[Y0:Y1,X0:X1]; L=lum(S); m=L>L.max()*th
    x0,y0,x1,y1=box(m); C=rowcol(S,m,y0,y1); hh=h or (y1-y0)
    lim=(maxr or X1-X0-2)-(x0 if al=='l' else 0)
    if al=='c': lim=(X1-X0)-4
    if al=='r': lim=x1-2
    A=cover(txt,wt,hh*.94,lim,sp); px={'l':x0,'c':(x0+x1)/2,'r':x1}[al] if x is None else x-X0
    c=place(S.shape[:2],*A,px,y0+dy,y1+dy,al); F=np.clip(ds(c)*1.08,0,1)
    # 빛번짐: 원본처럼 위아래로 길게
    k=np.concatenate([np.arange(1,vg+1),np.arange(vg-1,0,-1)]).astype(np.float32); k/=k.sum()
    G=cv2.sepFilter2D(F.astype(np.float32),-1,np.array([.2,.6,.2],np.float32),k)
    gm=C[(y0+y1)//2]; R=C[:,None]*F[:,:,None]+(gm*ga*2.2)[None,None]*(G*(1-F))[:,:,None]
    a[Y0:Y1,X0:X1,:3]=np.clip(R,0,255).round(); return (x0+X0,y0+Y0,x1+X0,y1+Y0)
def dark_text(a,txt,reg,wt='E',h=None,al='c',ref=None,keepx=None,sp=0):
    """줄무늬 단추 위 어두운 글자: 바탕은 같은 줄의 글자 없는 곳으로 되살림"""
    X0,Y0,X1,Y1=reg; S=a[Y0:Y1,X0:X1,:3].astype(np.float32); L=S.max(2)
    bg=np.percentile(L,85,axis=1,keepdims=True); m=(L<bg*.45)&(bg>90); x0,y0,x1,y1=box(m)
    dk=np.median(S[L<=np.percentile(L[m],30)],0)
    lx,rx=max(0,x0-4),min(S.shape[1],x1+4)
    A0=S[:,max(0,lx-6):lx].mean(1) if lx>1 else S[:,rx:rx+6].mean(1); B0=S[:,rx:rx+6].mean(1) if rx<S.shape[1]-1 else A0
    t=np.linspace(0,1,rx-lx)[None,:,None]; S[:,lx:rx]=A0[:,None]*(1-t)+B0[:,None]*t
    A=cover(txt,wt,(h or y1-y0)*.95,(X1-X0-8 if al=='c' else X1-X0-x0-8),sp); px=(x0+x1)/2 if al=='c' else x0
    F=np.clip(ds(place(S.shape[:2],*A,px,y0,y1,al))*1.05,0,1)[:,:,None]
    sh=cv2.GaussianBlur(F[:,:,0].astype(np.float32),(0,0),1.6)[:,:,None]*.25
    S=S*(1-np.maximum(F,sh))+dk*F; a[Y0:Y1,X0:X1,:3]=np.clip(S,0,255).round(); return x0+X0,y0+Y0,x1+X0,y1+Y0
def outl_text(a,txt,reg,al='l',wt='E',h=None,x=None,sp=0,lim=None,clear=None,r=2.2,yc=None):
    """투명 바탕, 어두운 테두리 글자"""
    X0,Y0,X1,Y1=reg; S=a[Y0:Y1,X0:X1].astype(np.float32); L=lum(S)*S[:,:,3]/255; m=L>L.max()*.6; x0,y0,x1,y1=box(m); C=rowcol(S,m,y0,y1)
    if yc: y0,y1=yc-6.5,yc+6.5
    od=S[(S[:,:,3]>150)&(lum(S)<60)]; oc=np.median(od[:,:3],0) if len(od) else np.array([10,14,18]); om=np.percentile(od[:,3],80) if len(od) else 200
    S[:]=0; S[:,:,:3]=oc
    A=cover(txt,wt,(h or y1-y0)-.3,lim or X1-X0-4,sp); px={'l':x0,'c':(x0+x1)/2,'r':x1}[al] if x is None else x-X0
    c=place(S.shape[:2],*A,px,y0,y1,al); F=np.clip(ds(c)*1.05,0,1); q=int(r*K); yy,xx=np.ogrid[-q:q+1,-q:q+1]
    O=cv2.dilate(c,((xx*xx+yy*yy)<=q*q).astype(np.uint8)); O=cv2.GaussianBlur(ds(O).astype(np.float32),(0,0),.9)*om/255
    al_=F+(O*(1-F)); col=(C[:,None]*F[:,:,None]+oc*(O*(1-F))[:,:,None])/np.maximum(al_,1e-4)[:,:,None]
    S[:,:,:3]=np.where(al_[:,:,None]>.004,col,oc); S[:,:,3]=al_*255; a[Y0:Y1,X0:X1]=np.clip(S,0,255).round(); return x0+X0,y0+Y0,x1+X0,y1+Y0
def load(n): return np.array(Image.open(f'img/jp/{n}.png').convert('RGBA'))
