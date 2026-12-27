"""center.py N : 메모리의 임무 위치표에서 N번을 화면 가운데, 나머지는 구석으로"""
import sys,struct; sys.path.insert(0,'tools')
import god,mem,tdt
from dt import *
def table():
    v=V(); return v.get((T,H('GP/mission/common/missionSelectBaseData',37)))
def go(N,home=None):
    d=table(); nf,R=tdt.parse(d); key=d[R[1][0]+8:R[1][0]+40]  # 바뀌지 않는 뒷부분
    c=0
    for b,s in mem.regions(god.h):
        if b+s<0x480000000 or b>0x500000000: continue
        m=mem.read(god.h,b,s) or b''; p=m.find(d[:64])
        while p>=0:
            for r in R[1:]:
                o=r[0]; x=[f&4095 for f in r[3]]
                q=m[p+o+x[0]]
                if q==N: mem.write(god.h,b+p+o+x[2],struct.pack('<2H',617,405)); print('표',hex(b+p),'지도',m[p+o+x[1]]); c+=1
                else: mem.write(god.h,b+p+o+x[2],struct.pack('<2H',60+q*9,650))
            p=m.find(d[:64],p+1)
    print('찾음',c)
if __name__=='__main__': go(int(sys.argv[1]))
