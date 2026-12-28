"""mkv3k.py: 실기용 out/006 묶음 + 색 고친 셰이더 2개(색 합성 gxpfix, 도색 압축 dxtfix) → out/vita3k/GxArchivedFile006.dat. build.py 다음에 항상 돌릴 것"""
import sys;sys.path.insert(0,'tools')
from gdat import G; from view import V,pack; import tdt; from gxpfix import psb; from dxtfix import fix
K=(0xa0b392df,0xcd5c6610); Q=(0xa0b392df,0x664f95b0); a=G('out/GxArchivedFile006.dat'); assert K not in a.d and Q not in a.d
I={k:a.raw(k) for k in a.d}; v=V(); N={K:psb(v.get(K)),Q:fix(v.get(Q))[0]}
for k,o in N.items(): assert len(o)==len(v.get(k)); I[k]=tdt.wrap(v.raw(k),o)
P='out/vita3k/GxArchivedFile006.dat'; pack(I,P); b=G(P)
assert len(b.d)==len(a.d)+2 and all(a.get(k)==b.get(k) for k in a.d) and all(b.get(k)==o for k,o in N.items()); print('항목',len(a.d),'→',len(b.d),'나머지 모두 같음')
