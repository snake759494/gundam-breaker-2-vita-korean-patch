"""usm → 영상 흐름 꺼내기: vid.py 이름 → t/이름.264 / 화면 모아보기"""
import sys,struct,mmap,os,cv2,numpy as np; sys.path.insert(0,'tools'); from usm import D
def ext(p,o):
    f=open(p,'rb'); m=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ); p=0; L=[]
    with open(o,'wb') as g:
        while p+32<=len(m):
            n,h,pad=struct.unpack('>IHH',m[p+4:p+12])
            if m[p:p+4]==b'@SFV' and m[p+15]&3==0: a=p+8+h; g.write(m[a:a+n-h-pad]); L.append((a,n-h-pad))
            p+=8+n
    return L
if __name__=='__main__':
    os.makedirs('t',exist_ok=True)
    for b in sys.argv[1:]:
        L=ext(D+b+'.usm','t/'+b+'.264'); h=open('t/'+b+'.264','rb').read(40).hex(); c=cv2.VideoCapture('t/'+b+'.264'); i=0; S=[]
        while 1:
            r,f=c.read()
            if not r: break
            if i==0: sh=f.shape
            if i%45==0: S.append(cv2.resize(f,(320,181)))
            i+=1
        print(b,len(L),i,sh,h)
        while len(S)%6: S.append(S[0]*0)
        cv2.imwrite('t/'+b+'.png',np.vstack([np.hstack(S[j:j+6]) for j in range(0,len(S),6)]))
