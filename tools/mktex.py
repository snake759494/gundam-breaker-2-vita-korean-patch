import sys,glob,os,pickle; sys.path.insert(0,'tools')
from draw import *; from spec import *
O={}
def go(n,f):
    a=O.get(n); a=load(n) if a is None else a
    try: f(a); O[n]=a
    except Exception as e: print('실패',n,type(e).__name__,e)
def main():
    for n,t in G.items(): go(n,lambda a:glow_text(a,t,vg=4 if a.shape[0]<30 else 7,ga=.1 if a.shape[0]<30 else .16))
    for n,t in R.items(): go(n,lambda a:glow_text(a,t,al='r',vg=4 if a.shape[0]<30 else 7,ga=.1 if a.shape[0]<30 else .22))
    for n,t in CT.items(): go(n,lambda a:glow_text(a,t,al='c'))
    for n,(r,t) in D.items(): go(n,lambda a:dark_text(a,t,r,al='l' if n[0] in '79' else 'c'))
    # 붉은 알림
    for n,t1,t2,r2 in (('043dc945','커패시티 초과','기체 성능이 크게 떨어집니다',(52,46,252,68)),('043e8f22','출격 불가','모듈 슬롯을 초과했습니다',(32,46,272,68)),('043f54ff','출격 불가','건프라가 불완전합니다',(84,46,221,68))):
        go(n,lambda a:dark_text(a,t1,(84,25,220,43))); go(n,lambda a:glow_text(a,t2,r2,al='c',vg=3,ga=.25))
    for n,I in (('0a4542b1',((9,38,'적'),(51,80,'녹'),(92,122,'청'))),('25f06283',((8,34,'색상'),(50,76,'채도'),(92,118,'명도')))):
        w=34 if n[0]=='0' else 48
        for y0,y1,t in I: go(n,lambda a:glow_text(a,t,(0,y0,w,y1),vg=5,ga=.14))
    go('b6cee727',lambda a:glow_text(a,'비밀번호',(0,0,112,40))); go('b6cee727',lambda a:glow_text(a,'생략 가능',(118,6,184,36),al='r',vg=2,ga=.3))
    go('b6cfad04',lambda a:glow_text(a,'행거 코멘트',(0,0,184,37))); go('b6cfad04',lambda a:glow_text(a,'생략 가능',(118,37,184,60),al='r',vg=2,ga=.3))
    # 다섯 판: 글자 없는 바탕은 서로 겹쳐서 얻음
    P={'0e63bacd':'기체 이름 편집','39b5eec0':'페인트','81ab6d92':'포토그래프','a1e29e34':'스크래치','bab1180c':'웨폰 빌드','c75f52a3':'어셈블'}
    S=np.stack([load(n) for n in P]).astype(np.float32); X0,Y0,X1,Y1=26,16,176,39
    Z=S[:,Y0:Y1,X0:X1]; Lz=Z[:,:,:,:3].max(3)*(Z[:,:,:,3]/255); ms=np.stack([cv2.dilate((l>120).astype(np.uint8),np.ones((5,5),np.uint8)) for l in Lz])
    ms[:,:,142:]=0; w=(1-ms)[:,:,:,None].astype(np.float32); hole=(w.sum(0)==0)[:,:,0].astype(np.uint8); b0=(Z*w).sum(0)/np.maximum(w.sum(0),1)
    b0=np.dstack([cv2.inpaint(np.dstack([b0[:,:,c].clip(0,255).astype(np.uint8)]*3),hole,3,cv2.INPAINT_TELEA)[:,:,0] for c in range(4)]).astype(np.float32)
    bg=S[0].copy(); bg[Y0:Y1,X0:X1]=b0
    for k,(n,t) in enumerate(P.items()):
        a=S[k]; s=a[Y0:Y1,X0:X1]; m=(lum(s)>170)&(s[:,:,3]>150); x0,_,_,_=box(m); y0,y1=4,22; m[:4]=0; m[22:]=0; C=rowcol(s,m,y0,y1)
        b=bg[Y0:Y1,X0:X1].copy(); A=cover(t,'H',y1-y0-.4,X1-X0-6); F=np.clip(ds(place(b.shape[:2],*A,x0,y0,y1,'l'))*1.05,0,1)
        g=cv2.GaussianBlur(F.astype(np.float32),(0,0),2.0)*.45; w=np.maximum(F,g)[:,:,None]
        al=b[:,:,3:]/255; na=w+al*(1-w); col=(C[:,None]*w+b[:,:,:3]*al*(1-w))/np.maximum(na,1e-3)
        a[Y0:Y1,X0:X1]=np.concatenate([col,na*255],2); O[n]=np.clip(a,0,255).round().astype(np.uint8)
    r=lambda i:(9+30*i,35+30*i)
    for n,Lf,Rt in (('ac62a64d',{0:'라디오 채팅',1:'슈팅 모드',2:'사격 공격',5:'옵션 장비 전환',7:'이동'},['메뉴','록온 모드','가드','근접 공격 A','근접 공격 B','옵션 장비','점프/부스트','카메라 조작']),
      ('ac966f24',{0:'록온 모드',1:'슈팅 모드',2:'사격 공격',4:'옵션 장비 전환',5:'이동',7:'각성'},['가드','근접 공격 A','근접 공격 B','옵션 장비','점프/부스트','카메라 조작','메뉴','라디오 채팅'])):
        for i,t in Lf.items(): go(n,lambda a:outl_text(a,t,(0,r(i)[0],131,r(i)[1]),al='r',h=13,yc=13))
        for i,t in enumerate(Rt): go(n,lambda a:outl_text(a,t,(396,r(i)[0],528,r(i)[1]),h=13,yc=13))
    for n,t,x in (('5af7961f','없음',130),('7559132c','밀리터리 위장',124),('8fba9039','스플리터 위장',120),('aa1c0d46','도트 위장',120)): go(n,lambda a:outl_text(a,t,(x,4,300,36)))
    def lg(a,reg,ox,add):
        X0,Y0,X1,Y1=reg; s=a[Y0:Y1,X0:X1].astype(np.float32); v=lum(s)*(1 if add else s[:,:,3]/255); m=v>200; x0,y0,x1,y1=box(m)
        A=cover('건담 브레이커','H',(y1-y0)*.93,x1-x0-1,ital=.2); 
        if A[0].shape[1]<(x1-x0)*K*.97: A=(cv2.resize(A[0],((x1-x0)*K,A[0].shape[0])),)+A[1:]
        F=np.clip(ds(place(s.shape[:2],*A,x0,y0,y1,'l'))*1.05,0,1).astype(np.float32); b=a[Y0:Y1,ox:ox+6].astype(np.float32).mean(1)
        hm=cv2.dilate((v>75).astype(np.uint8),np.ones((5,5),np.uint8)); hm[:1]=0; ip=lambda c:cv2.inpaint(np.dstack([s[:,:,c].astype(np.uint8)]*3),hm,4,cv2.INPAINT_TELEA)[:,:,0].astype(np.float32)
        if add:
            for c in range(3): s[:,:,c]=ip(c)*(1-F)+255*F
        else:
            sh=ip(3)/255; al=F+sh*(1-F); s[:,:,:3]=(255*F/np.maximum(al,1e-3))[:,:,None]; s[:,:,3]=al*255
        a[Y0:Y1,X0:X1]=np.clip(s,0,255).round()
    go('db80d373',lambda a:lg(a,(232,170,454,208),456,True)); go('0d9f724d',lambda a:lg(a,(276,212,536,252),538,False))
if __name__=='__main__':
    main(); os.makedirs('img/ko',exist_ok=True)
    for n,a in O.items(): Image.fromarray(a).save(f'img/ko/{n}.png')
    J=pickle.load(open('text/tex_jp.pkl','rb')); pickle.dump({(0xfc397bb3,int(n,16)):tex.enc(J[int(n,16)],a) for n,a in O.items()},open('out/items_tex.pkl','wb')); print(len(O),'장, 안 바꾼 것:',[ '%08x'%h for h in J if '%08x'%h not in O])
    from sheet import sheet
    ns=sorted(O,key=lambda n:(O[n].shape,n)); fs=[p for n in ns for p in (f'img/jp/{n}.png',f'img/ko/{n}.png')]
    sheet('shots/s2.png',1500,fs)
