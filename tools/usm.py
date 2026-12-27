"""USM 자막(@SBT) 읽기·바꾸기"""
import struct,glob,os,mmap
D='v3kpref/ux0/app/PCSG00412/finalizedPSP2/GP/movie/'
def subs(p):
    f=open(p,'rb'); m=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ); p=0; R=[]
    while p+32<=len(m):
        t=m[p:p+4]; n,h,pad=struct.unpack('>IHH',m[p+4:p+12])
        if t==b'@SBT' and m[p+15]&3==0:
            a=p+8+h; ln=n-h-pad; R.append((p,n,h,pad,m[a:a+ln]))
        p+=8+n
    return R
if __name__=='__main__':
    for q in sorted(glob.glob(D+'[am]*.usm')):
        b=os.path.basename(q)[:-4]; R=subs(q); print('#',b,len(R))
        if '_asia' in b: continue
        for p,n,h,pad,x in R:
            l,tb,st,du,sz=struct.unpack('<5I',x[:20]); print(b,p,l,tb,st,du,sz,n,h,pad,repr(x[20:20+sz].decode('utf8','replace')))
