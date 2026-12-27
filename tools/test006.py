"""점검용 006.dat: 모든 임무 해금 → 에뮬 폴더에만"""
import sys,os; sys.path.insert(0,'tools')
from view import V,pack
from gdat import G
from dt import H,T
import tdt
v=V(); D='v3kpref/ux0/app/PCSG00412/masterPSP2/GxArchivedFile006.dat'
g=G('out/GxArchivedFile006.dat'); it={k:g.raw(k) for k in g.d}
k=(T,H('GP/mission/common/missionReleaseData',37)); d=bytearray(v.get(k)); nf,R=tdt.parse(bytes(d)); n=0
for r in R[1:]:
    d[r[0]+(r[3][1]&4095)]=1
    for f in r[3][2:]: d[r[0]+(f&4095)]=0xff; n+=1
it[k]=tdt.wrap(v.raw(k),bytes(d))
# 거대 보스 부위 체력 1
m=0
for a in range(1,30):
    for b in range(a*10,a*10+5):
        k=(T,H(f'GP/ma/ma{a:02d}/ma{b:03d}/maParam',37))
        try: d=bytearray(v.get(k))
        except KeyError: continue
        nf,R=tdt.parse(bytes(d))
        for r in R:
            if len(r[3])>25 and r[3][2]>>12==0:
                f=r[3][7]; o=r[0]+(f&4095); d[o:o+(1 if f>>12==5 else 2)]=(1).to_bytes(1 if f>>12==5 else 2,'little'); m+=1
        it[k]=tdt.wrap(v.raw(k),bytes(d))
print('보스 부위',m); pack(it,D); print(n,len(it))
