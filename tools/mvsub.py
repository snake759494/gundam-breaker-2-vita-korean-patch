"""영상 자막 바꾸기 → out/movie/*.usm (자막이 있는 것만). -i 면 에뮬 폴더에 바로 씀"""
import sys,pickle,glob,os,struct,shutil; sys.path.insert(0,'tools')
from build import ko
import usm
def table():
    K=ko(); M={s:K[n] for n,s,w in pickle.load(open('text/src.pkl','rb'))}
    for s,k in list(M.items()):
        a,b=s.split('<br><br>'),k.split('<br><br>')
        if len(a)==len(b)>1:
            for x,y in zip(a,b): M.setdefault(x,y)
    M.update({'無礼だぞ！':'무례하다!','当然だ':'그렇다','核攻撃で地上をすり下ろすか':'핵으로 지상을 갈아 버리겠다?','そこで出会うガンダムと呼ばれる機体を駆り<br>キミは地球の危機と対峙する！':'그곳에서 만난 건담이란 기체를 몰고<br>당신은 지구의 위기에 맞선다!'}); return M
def patch(q):
    """[(파일 위치, 새 바이트)]"""
    M=table(); R=[]
    for p,n,h,pad,x in usm.subs(q):
        l,tb,st,du,sz=struct.unpack('<5I',x[:20])
        if l: continue
        s=x[20:20+sz].rstrip(b'\0').decode()
        if s not in M: 
            print('번역 없음',q,s); continue
        t=M[s].encode()+b'\0\0'; cap=n-h
        if 20+len(t)>cap: print('김',cap-20,len(t),s,M[s]); continue
        R.append((p+10,struct.pack('>H',cap-20-len(t)))); R.append((p+8+h,struct.pack('<5I',l,tb,st,du,len(t))+t.ljust(cap-20,b'\0')))
    return R
if __name__=='__main__':
    n=0
    for q in sorted(glob.glob('base/movie/*.usm')):
        R=patch(q)
        if '-i' in sys.argv:
            with open(usm.D+os.path.basename(q),'r+b') as f:
                for a,b in R: f.seek(a); f.write(b)
        n+=len(R)//2; print(os.path.basename(q),len(R)//2)
    print(n)
