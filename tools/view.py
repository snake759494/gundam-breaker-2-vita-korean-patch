"""아카이브 0~5를 덧씌워 본 모습"""
import os,struct
from gdat import G
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','v3kpref/ux0/app/PCSG00412/masterPSP2/GxArchivedFile%03d.dat')
class V:
    def __init__(s):
        s.S=[G(D%i) for i in range(6)]; s.m={}
        for i,g in enumerate(s.S):
            for k in g.d: s.m[k]=i
    def get(s,k): return s.S[s.m[k]].get(k)
    def raw(s,k): return s.S[s.m[k]].raw(k)
def pack(items,p):
    """{(종류,이름): 항목 바이트} → 새 아카이브"""
    K=sorted(items); o=8+16*len(K); t=bytearray(b'GDAT'+struct.pack('>I',len(K)))
    for k in K: t+=struct.pack('>4I',*k,o,len(items[k])); o+=len(items[k])
    with open(p,'wb') as f:
        f.write(t); [f.write(items[k]) for k in K]
