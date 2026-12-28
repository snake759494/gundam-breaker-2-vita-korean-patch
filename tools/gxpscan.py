"""texture buffer를 쓰는 GXP 찾기: 묶음 번호 → (key, 안쪽 위치, 크기, 대응표)"""
import sys,struct,re; sys.path.insert(0,'tools')
from gdat import G
def info(b):
    U=lambda o:struct.unpack_from('<I',b,o)[0]
    if U(0x60)==0 or not U(0x14)&1: return None
    N={};po=0x28+U(0x28)
    for i in range(U(0x24)):
        p=po+i*16
        if struct.unpack_from('<H',b,p+4)[0]&15==2: N[U(p+12)]=(b[p+U(p):b.index(b'\0',p+U(p))].decode(),struct.unpack_from('<H',b,p+6)[0])
    T={}
    for k in range(U(0x88)):
        r,s=struct.unpack_from('<HH',b,0x8c+U(0x8c)+4*k); T[s]=(r//4,r%4)
    D=[struct.unpack_from('<HH',b,0x84+U(0x84)+4*k) for k in range(U(0x80))]
    return N,T,D
if __name__=='__main__':
    n=int(sys.argv[1]); g=G(f'v3korig/ux0/app/PCSG00412/masterPSP2/GxArchivedFile{n:03}.dat')
    for k,(o,z) in g.d.items():
        g.f.seek(o); h=g.f.read(0x90)
        if h[0x80:0x84]==b'BILZ' and struct.unpack_from('>I',h,0x84)[0]>40_000_000: continue
        d=g.get(k)
        for m in re.finditer(rb'GXP\0\x01[\x04\x05]',d):
            i=m.start(); z=struct.unpack_from('<I',d,i+8)[0]
            if z<0x80 or i+z>len(d): continue
            try: r=info(d[i:i+z])
            except Exception as e: print('ERR',k,i,e); continue
            if r:
                bad=sorted(s//4 for s,(q,w) in r[1].items() if s//4!=q)
                print(n,'%08x_%08x'%k,len(d),hex(i),z,'어긋남',len(set(bad)),'표본기',len(r[0]),flush=True)
