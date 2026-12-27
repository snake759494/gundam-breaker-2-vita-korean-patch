"""전자 설명서 다시 그리기 엔진. 4쪽을 이은 판(1920x1088) 좌표로 그린 뒤 쪽마다 나눔"""
import re,numpy as np
from collections import Counter
from PIL import Image,ImageDraw,ImageFont
SRC='v3kpref/ux0/app/PCSG00412/sce_sys/manual/%03d.png'
FP={'b':'../NanumSquareNeo-cBd.ttf','r':'../NanumSquareNeo-bRg.ttf','e':'../NanumSquareNeo-dEb.ttf','h':'../NanumSquareNeo-eHv.ttf'}
_f={}
def F(k,s):
    if (k,s) not in _f: _f[k,s]=ImageFont.truetype(FP[k],s)
    return _f[k,s]
COL={'k':(26,20,20),'w':(255,255,255),'r':(214,0,24),'o':(243,152,0)}
TOK=re.compile(r'\{[^}]+\}')
class G:
    def __init__(s,g):
        s.g=g; s.im=Image.new('RGB',(1920,1088))
        for i in range(4):
            if g*4+i<35: s.im.paste(Image.open(SRC%(g*4+i+1)).convert('RGB'),(i%2*960,i//2*544))
        s.o=s.im.copy(); s.d=ImageDraw.Draw(s.im)
    def mode(s,b):
        a=np.asarray(s.o.crop(tuple(int(v) for v in b))).reshape(-1,3); return tuple(int(v) for v in Counter(map(tuple,a)).most_common(1)[0][0])
    def erase(s,b): s.d.rectangle((b[0],b[1],b[2]-1,b[3]-1),fill=tuple(int(v) for v in s.mode(b)))
    # 글 조각: 글자/그림기호
    def iw(s,t,sz): return sz*1.1 if t in('{O}','{X}','{S}','{T}') else sz*2.05 if t in('{L}','{R}') else sz*1.0
    def width(s,t,fn,sz):
        w=0;p=0
        for m in TOK.finditer(t): w+=F(fn,sz).getlength(t[p:m.start()])+s.iw(m[0],sz); p=m.end()
        return w+F(fn,sz).getlength(t[p:])
    def icon(s,t,x,yc,sz,inv=False):
        ic=(255,255,255); k=8; w=int(np.ceil(s.iw(t,sz))); n=w*k; h=int(sz*1.2)*k; I=Image.new('L',(n,h)); M=Image.new('L',(n,h)); d=ImageDraw.Draw(I); m=ImageDraw.Draw(M); c=(n/2,h/2)
        col=COL['k']
        if t in('{L}','{R}'):
            m.rounded_rectangle((k*.6,h*.14,n-k*1.2,h*.88),k*1.5,fill=255); f=F('h',int(h*.5)); d.text((c[0],c[1]+k*.2),t[1],font=f,fill=255,anchor='mm')
        elif t[1:-1].isdigit():
            r=sz*k*.46; m.ellipse((c[0]-r,c[1]-r,c[0]+r,c[1]+r),fill=255); f=F('h',int(sz*k*(.62 if len(t)==3 else .5))); d.text(c,t[1:-1],font=f,fill=255,anchor='mm'); col=COL['r']
        elif t=='{*}':
            r=sz*k*.42; m.ellipse((c[0]-r,c[1]-r,c[0]+r,c[1]+r),fill=255); col=COL['r']
        else:
            r=sz*k*.5; q=sz*k*.24; lw=int(sz*k*.09); m.ellipse((c[0]-r,c[1]-r,c[0]+r,c[1]+r),fill=255); r2=r*.84; d.ellipse((c[0]-r2,c[1]-r2,c[0]+r2,c[1]+r2),outline=255,width=int(k*.7))
            if t=='{O}': d.ellipse((c[0]-q,c[1]-q,c[0]+q,c[1]+q),outline=255,width=lw)
            if t=='{X}': d.line((c[0]-q,c[1]-q,c[0]+q,c[1]+q),fill=255,width=lw); d.line((c[0]-q,c[1]+q,c[0]+q,c[1]-q),fill=255,width=lw)
            if t=='{S}': q*=.9; d.rectangle((c[0]-q,c[1]-q,c[0]+q,c[1]+q),outline=255,width=lw)
            if t=='{T}': d.polygon([(c[0],c[1]-q*1.15),(c[0]+q*1.1,c[1]+q*.75),(c[0]-q*1.1,c[1]+q*.75)],outline=255,width=lw)
        if inv and t in('{L}','{R}'): col,ic=ic,(20,16,16)
        sm=lambda a:a.resize((w,h//k),Image.LANCZOS); M=sm(M); I=sm(I); y=int(round(yc-h/k/2)); x=int(round(x))
        s.im.paste(Image.new('RGB',M.size,col),(x,y),M); s.im.paste(Image.new('RGB',M.size,ic),(x,y),I)
    def line(s,x,yc,t,fn,sz,col):
        p=0; f=F(fn,sz)
        def tx(q):
            nonlocal x
            if q: s.d.text((round(x),yc),q,font=f,fill=col,anchor='lm'); x+=f.getlength(q)
        for m in TOK.finditer(t): tx(t[p:m.start()]); s.icon(m[0],x,yc,sz,col==COL['w']); x+=s.iw(m[0],sz); p=m.end()
        tx(t[p:])
    def wrap(s,t,w,fn,sz):
        O=[]
        for par in t.split('|'):
            cur=''
            for wd in par.split(' '):
                c=(cur+' '+wd) if cur else wd
                if s.width(c,fn,sz)<=w or not cur: cur=c
                else: O.append(cur); cur=wd
            O.append(cur)
        return O
    def B(s,x0,x1,yc,n,t,col='k',sz=15,pitch=18.4,al='l',fn='b',ind=0,maxn=None,ex=None):
        s.erase((x0-1,yc-10,(ex or x1)+3,yc+(n-1)*pitch+10)); L=s.wrap(t,x1-x0-ind,fn,sz)
        lim=maxn or n
        while len(L)>lim and sz>11: sz-=1; L=s.wrap(t,x1-x0-ind,fn,sz)
        if len(L)>lim: print('넘침',s.g,x0,yc,t[:20],len(L),lim)
        for i,l in enumerate(L):
            w=s.width(l,fn,sz)
            if w>x1-x0+3: print('김',s.g,x0,yc,l)
            s.line(x0+(ind if i else 0)+((x1-x0-w)/2 if al=='c' else x1-x0-w if al=='r' else 0),yc+i*pitch,l,fn,sz,COL[col] if isinstance(col,str) else col)
    def C(s,x0,y0,x1,y1,t,al='l',sz=15,fn='b',pitch=None,pad=6):
        b=(x0+2,y0+2,x1-1,y1-1); s.erase(b); bg=s.mode(b); col=COL['w'] if sum(bg)<250 else COL['k']
        while 1:
            L=s.wrap(t,x1-x0-pad*2+2,fn,sz); P=pitch or sz*1.16
            if (len(L)*P<=y1-y0+1 and max(s.width(l,fn,sz) for l in L)<=x1-x0-pad-1) or sz<=10: break
            sz-=1
        if len(L)*P>y1-y0+3 or max(s.width(l,fn,sz) for l in L)>x1-x0: print('칸 넘침',s.g,x0,y0,t[:20])
        for i,l in enumerate(L):
            w=s.width(l,fn,sz); s.line(x0+pad if al=='l' else (x0+x1-w)/2,(y0+y1)/2+.5+(i-(len(L)-1)/2)*P,l,fn,sz,col)
    def T(s,xs,ys,rows,sz=15):
        for r,(y0,y1) in zip(rows,zip(ys,ys[1:])):
            if isinstance(r,str): s.C(xs[0],y0,xs[-1],y1,r,'c',sz,'e')
            else:
                for t,x0,x1 in zip(r,xs,xs[1:]):
                    if t is not None: s.C(x0,y0,x1,y1,t,'l',sz)
    def stripes(s,x0,y0,x1,y1,xc):
        """x0~xc 구간의 줄무늬를 xc 오른쪽 무늬로 채움"""
        a=np.asarray(s.o).astype(int)[y0:y1]; ref=a[:,xc:x1]
        P=min(range(6,min(60,(x1-xc)//2+1)),key=lambda p:np.abs(ref[:,p:]-ref[:,:-p]).mean()+p*.02)
        out=np.asarray(s.im).copy()
        for x in range(x0,xc): out[y0:y1,x]=a[:,xc+((x-xc)%P)]
        s.im=Image.fromarray(out.astype(np.uint8)); s.d=ImageDraw.Draw(s.im)
    def H(s,x0,x1,yc,xe,t):
        s.stripes(x0,int(yc)-10,x1-1,int(yc)+11,xe); s.line(x0+6,yc,t,'e',16,COL['w'])
    def S(s,x0,x1,yc,xt,t):
        yc=int(yc); w=s.width(t,'e',16); xn=int(x0+w+10); s.d.rectangle((x0-2,yc-10,xt-1,yc+10),fill=(255,255,255))
        if xn<xt-4: s.stripes(xn,yc-10,x1,yc+11,xt+2)
        elif xn>xt+4: s.d.rectangle((xt-1,yc-10,xn-6,yc+10),fill=(255,255,255))
        s.line(x0,yc,t,'e',16,COL['o'])
    def K(s,x0,xm,x1,yc,l,r,sz=16):
        for a,b,t in ((x0+5,xm-1,l),(xm+2,x1-9,r)):
            s.erase((a,yc-9,b,yc+10)); z=sz
            while s.width(t,'e',z)>b-a-5 and z>10: z-=1
            s.line(a+(1 if a<xm else 4),yc+.5,t,'e',z,COL['w'] if a<xm else COL['k'])
    def R(s,x0,x1,yc,t): s.erase((x0+26,yc-9,x1-5,yc+10)); s.line(x0+27,yc+.5,t,'e',16,COL['r'])
    def TT(s,x0,x1,yc,t,sz=13): s.erase((x0-2,yc-9,x1,yc+10)); s.line(x0,yc,t,'e',sz,COL['r'])
    def L(s,x0,x1,yc,t,sz=16,h=10,al='c'):  # 단색 이름표
        b=(x0,yc-h,x1,yc+h); s.erase(b); bg=s.mode(b); col=COL['w'] if sum(bg)<420 else COL['k']
        while s.width(t,'e',sz)>x1-x0-2 and sz>9: sz-=1
        w=s.width(t,'e',sz); s.line((x0+x1-w)/2 if al=='c' else x0+2,yc+.5,t,'e',sz,col)
    def D(s,x0,xn,yc,t):
        s.erase((x0-1,yc-10,xn-4,yc+10)); s.line(x0,yc,t,'e',16,COL['k']); x=xn-10; e=x0+s.width(t,'e',16)+8
        while x>e: s.d.rectangle((x,yc-1,x+1,yc),fill=COL['k']); x-=6
    def save(s):
        for i in range(4):
            if s.g*4+i<35: s.im.crop((i%2*960,i//2*544,i%2*960+960,i//2*544+544)).save('img/man/%03d.png'%(s.g*4+i+1))
        W=Image.new('RGB',(1920,1088)); W.paste(s.im); W.save('shots/k%d.png'%s.g)
