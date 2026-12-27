"""표 이름으로 내용 보기: dt.py GP/... [줄수]"""
import sys,struct;sys.path.insert(0,'tools')
from view import V
import tdt
def H(s,h=0):
    for c in s.encode(): h=(h*37+c)&0xffffffff
    return h
T=0x2c1cf0e2
def cell(d,o,f):
    t,p=f>>12,o+(f&4095)
    if t==7: return None
    if t==0: return d[p:d.index(b'\0',p)].decode('utf8','replace')
    if t==1: return struct.unpack_from('<i',d,p)[0]
    if t==2: return round(struct.unpack_from('<f',d,p)[0],4)
    if t in(3,4,5,6,8): return struct.unpack_from({3:'<I',4:'<f',5:'b',6:'<H',8:'<h'}[t],d,p)[0] if p+4<=len(d)+3 else None
    return (t,d[p:p+4].hex())
def tab(v,name):
    k=(T,H(name,37))
    try: d=v.get(k)
    except KeyError: return None
    nf,R=tdt.parse(d); return [[cell(d,r[0],f) for f in r[3]] for r in R]
if __name__=='__main__':
    v=V()
    for n in sys.argv[1:]:
        q=tab(v,n); print('==',n,q and len(q)); [print(i,r) for i,r in enumerate((q or [])[:int(__import__('os').environ.get('N','12'))])]
