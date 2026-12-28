"""gxpfix.py: 텍스처 번호를 텍스처 버퍼의 자리 순서와 같게 바꾼다(대응표도 함께 바꾸므로 실기에서의 뜻은 그대로)"""
import sys,struct; sys.path.insert(0,'tools')
from gxpscan import info
def perm(b):
    N,T,D=info(b); P={}
    for s,(r,w) in T.items():
        assert s%4==w,(s,r,w); assert P.setdefault(r,s//4)==s//4
    assert len(set(P.values()))==len(P)
    rest=[r for r in N if r not in P]; free=set(N)-set(P.values())
    for r in list(rest):
        if r in free: P[r]=r; free.discard(r); rest.remove(r)
    for r,s in zip(rest,sorted(free)): P[r]=s
    assert sorted(P)==sorted(N)==sorted(P.values()); return P
def fix(b):
    b=bytearray(b); U=lambda o:struct.unpack_from('<I',b,o)[0]; P=perm(bytes(b)); W=lambda o,v:struct.pack_into('<I',b,o,v)
    po=0x28+U(0x28)
    for i in range(U(0x24)):
        p=po+i*16
        if struct.unpack_from('<H',b,p+4)[0]&15==2: W(p+12,P[U(p+12)])
    for c,o in ((0x80,0x84),(0x88,0x8c)):
        for k in range(U(c)):
            q=o+U(o)+4*k; r=struct.unpack_from('<H',b,q)[0]; struct.pack_into('<H',b,q,P[r//4]*4+r%4)
    F=U(0x1c)|U(0x20)<<32; n=0
    for r in range(16): n|=(F>>4*r&15)<<4*P.get(r,r)
    W(0x1c,n&0xffffffff); W(0x20,n>>32)
    V=0x2c+U(0x2c); f=V+16+U(V+16)
    for q in range(struct.unpack_from('<H',b,V+12)[0]): assert U(f+16*q)&0x40f==0xf
    r=info(bytes(b)); assert all(s//4==x for s,(x,w) in r[1].items()); return bytes(b),P
def psb(d):
    z=struct.unpack_from('<I',d,0x48)[0]; g,P=fix(d[0x40:0x40+z]); t=bytearray(d[0x40+z:]); n=0
    for r,(nm,_) in info(d[0x40:0x40+z])[0].items():
        i=t.index(nm.encode()+b'\0'); assert struct.unpack_from('<I',t,i-12)[0]==12 and struct.unpack_from('<I',t,i-8)[0]==r
        struct.pack_into('<I',t,i-8,P[r]); n+=1
    print('텍스처',n,P); return d[:0x40]+g+bytes(t)
