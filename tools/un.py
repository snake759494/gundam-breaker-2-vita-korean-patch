"""짝 없는 공용 그림(주의 화면·전투 알림·안내) + 도움말 삽화 + 바탕 이름 사본 → out/items_tex2.pkl"""
import sys,pickle,os,zlib; sys.path.insert(0,'tools')
from draw import *
import how; U={}
L=lambda n:np.array(Image.open(f'img/un/{n}.png').convert('RGBA'))
for n,t in (('36e3eb67','적 에이스 기체 출현 확인!'),('eefb2001','다음 구역으로 이동하라'),('eefc3e06','규정 시간을 넘겼습니다'),('8ae5b9f8','작전 행동을 개시하라!'),('db5f372f','임무 실패')):
    a=L(n); glow_text(a,t,al='c',sp=7 if n[0]!='d' else 4,vg=2,ga=0); U[n]=a
a=L('1a4200b1')
for x0,x1,t in ((60,98,'선택'),(140,178,'결정'),(220,256,'뒤로')): outl_text(a,t,(x0+1,0,x1,32),x=x0+2,r=.1)
U['1a4200b1']=a
a=L('2a8bf85b'); glow_text(a,'PlayStation®Network 데이터는 짧은 시간의 연속 접속이 제한되어 있어',(54,8,756,31),vg=3,ga=.25,h=14.5,dy=-1); glow_text(a,'다시 접속하려면 잠시 시간을 두어야 합니다',(56,31,756,54),al='c',vg=3,ga=.25,h=14.5,dy=1); U['2a8bf85b']=a
for n in ('a8ea3728','a8ea376b'):
    a=L(n); how.one(a,16,120,180,156,'|절찬 발매 중!'); how.one(a,100,92,206,105,'|건담 브레이커','kH'); U[n]=a
for n in ('87169e9a','d31b80cd','8a91cb75'):
    a=L(n); z=a.shape[1]/960; I=lambda *v:[int(round(q*z)) for q in v]
    x0,y0,x1,y1=I(225,85,735,440) if n[0]=='8' and n[1]=='7' else (250,95,1040,600) if 0 else I(232,75,728,470); S=a[y0:y1,x0:x1,:3].astype(np.float32); bg=np.median(S.reshape(-1,3),0); m=np.abs(S-bg).max(2)>60; r=m.any(1); G=[];s=None
    for y,v in enumerate(list(r)+[False]):
        if v and s is None: s=y
        if not v and s is not None: G.append([s,y]); s=None
    G=[q for q in G if q[1]-q[0]>3*z]; g=[G[0]]
    for q in G[1:]:
        if q[0]-g[-1][1]<4*z: g[-1][1]=q[1]
        else: g.append(q)
    print(n,g); T=['주의','게임 소프트웨어를 권리자의 허락 없이','인터넷으로 전송, 배포하는 행위 및','위법한 인터넷 전송임을 알면서도','다운로드하는 행위는','법률로 엄격히 금지되어 있습니다.','여러분의 이해와 협력을','부탁드립니다.']; assert len(g)==8
    lx=np.flatnonzero(m[g[1][0]:].any(0))[0]; H=np.median([q[1]-q[0] for q in g[1:]]); O=np.tile(bg,(S.shape[0],S.shape[1],1))
    for i,((p,q),t) in enumerate(zip(g,T)):
        ink=S[p:q][m[p:q]]; c=np.median(ink[np.abs(ink-bg).sum(1)>=np.percentile(np.abs(ink-bg).sum(1),60)],0); h=(q-p) if i==0 else H; xs=np.flatnonzero(m[p:q].any(0)); cy=(p+q)/2
        A=cover(t,'E' if i==0 else 'B',h*.97,S.shape[1]-lx-4); F=np.clip(ds(place(S.shape[:2],*A,(xs[0]+xs[-1]+1)/2 if i==0 else lx,cy-h/2,cy+h/2,'c' if i==0 else 'l')),0,1)[:,:,None]; O=O*(1-F)+c*F
    a[y0:y1,x0:x1,:3]=np.clip(O,0,255).round(); U[n]=a
if __name__=='__main__':
    M=1<<32; R=pickle.load(open('t2.pkl','rb')); W={r[1]:r for r in R}
    def raw(k): r=W[k]; g=open(f'v3kpref/ux0/app/PCSG00412/masterPSP2/GxArchivedFile{r[0]}.dat','rb'); g.seek(r[2]); q=g.read(r[3]); return zlib.decompressobj().decompress(q[0x90:])
    O={}; P,tips=pickle.load(open('t6.pkl','rb')); HW=how.make(); T=0xfc397bb3
    for n,a in U.items(): k=int(n,16); O[T,k]=tex.enc(raw(k),a)
    for n,a in HW.items():
        b=tips[n]; k=P[b]; 
        for q in (b,k-0x43,k): O[T,q%M]=tex.enc(raw(q%M),a)
    J=pickle.load(open('text/tex_jp.pkl','rb')); I=pickle.load(open('out/items_tex.pkl','rb')); n=0
    for k in W:
        j=(k*37**3+((95*37+106)*37+112))%M
        if (T,j) in I and len(raw(k))==len(J[j]) and raw(k)[:8]==J[j][:8]: O[T,k]=I[T,j]; n+=1
        elif (T,j) in I: print('다름',hex(k),len(raw(k)),len(J[j]),raw(k)[:12].hex(),J[j][:12].hex())
    print('사본',n,'전체',len(O)); pickle.dump(O,open('out/items_tex2.pkl','wb'))
    Q=Image.new('RGB',(1500,1250),(60,60,60)); y=0
    for n in U:
        im=Image.fromarray(tex.dec(O[T,int(n,16)]) if not isinstance(tex.dec(O[T,int(n,16)]),Image.Image) else np.asarray(tex.dec(O[T,int(n,16)]))).crop((0,0,U[n].shape[1],U[n].shape[0])); x=0
        if im.height==720: continue
        if im.height==544: im=im.crop((190,60,770,480))
        if n=='a8ea376b': continue
        z=1.4 if im.height==160 else 2 if im.height<50 else 1; im=im.resize((int(im.width*z),int(im.height*z))); Q.paste(im,(x,y),im); y+=im.height+4
    Q.save('shots/x1.png')
